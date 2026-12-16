import argparse
import csv
import os
from typing import List, Iterable, Union

from PIL import Image
from wai.logging import LOGGING_WARNING
from wai.common.adams.imaging.locateobjects import LocatedObjects, LocatedObject
from wai.common.geometry import Polygon, Point
from seppl.variables import VariableSupporter, variable_list
from seppl.io import locate_files
from kasperl.api import Reader, AnnotationsOnlyReader, add_annotations_only_reader_param
from idc.api import ObjectDetectionData, locate_image


class ROIObjectDetectionReader(Reader, AnnotationsOnlyReader, VariableSupporter):

    def __init__(self, source: Union[str, List[str]] = None, source_list: Union[str, List[str]] = None,
                 suffix: str = "-rois.csv", resume_from: str = None, annotations_only: bool = None,
                 logger_name: str = None, logging_level: str = LOGGING_WARNING):
        """
        Initializes the reader.

        :param source: the filename(s)
        :param source_list: the file(s) with filename(s)
        :param suffix: the suffix of the ROI CSV files (eg -rois.csv)
        :type suffix: str
        :param resume_from: the file to resume from (glob)
        :type resume_from: str
        :param annotations_only: whether to read only the annotations and not the images
        :type annotations_only: bool
        :param logger_name: the name to use for the logger
        :type logger_name: str
        :param logging_level: the logging level to use
        :type logging_level: str
        """
        super().__init__(logger_name=logger_name, logging_level=logging_level)
        self.source = source
        self.source_list = source_list
        self.suffix = suffix
        self.resume_from = resume_from
        self.annotations_only = annotations_only
        self._inputs = None
        self._current_input = None

    def name(self) -> str:
        """
        Returns the name of the handler, used as sub-command.

        :return: the name
        :rtype: str
        """
        return "from-roicsv-od"

    def description(self) -> str:
        """
        Returns a description of the reader.

        :return: the description
        :rtype: str
        """
        return "Loads the bounding box and/or polygon definitions from the associated ROI .csv file."

    def _create_argparser(self) -> argparse.ArgumentParser:
        """
        Creates an argument parser. Derived classes need to fill in the options.

        :return: the parser
        :rtype: argparse.ArgumentParser
        """
        parser = super()._create_argparser()
        parser.add_argument("-i", "--input", type=str, help="Path to the CSV file(s) to read; glob syntax is supported; " + variable_list(obj=self), required=False, nargs="*")
        parser.add_argument("-I", "--input_list", type=str, help="Path to the text file(s) listing the CSV files to use; " + variable_list(obj=self), required=False, nargs="*")
        parser.add_argument("--resume_from", type=str, help="Glob expression matching the file to resume from, e.g., '*/012345-rois.csv'", required=False)
        parser.add_argument("-s", "--suffix", metavar="SUFFIX", type=str, default="-rois.csv", help="The suffix used by the ROI CSV files.", required=False)
        add_annotations_only_reader_param(parser)
        return parser

    def _apply_args(self, ns: argparse.Namespace):
        """
        Initializes the object with the arguments of the parsed namespace.

        :param ns: the parsed arguments
        :type ns: argparse.Namespace
        """
        super()._apply_args(ns)
        self.source = ns.input
        self.source_list = ns.input_list
        self.suffix = ns.suffix
        self.resume_from = ns.resume_from
        self.annotations_only = ns.annotations_only

    def generates(self) -> List:
        """
        Returns the list of classes that get produced.

        :return: the list of classes
        :rtype: list
        """
        return [ObjectDetectionData]

    def initialize(self):
        """
        Initializes the processing, e.g., for opening files or databases.
        """
        super().initialize()
        if self.suffix is None:
            raise Exception("No suffix defined!")
        if self.annotations_only is None:
            self.annotations_only = False
        self._inputs = None

    def read(self) -> Iterable:
        """
        Loads the data and returns the items one by one.

        :return: the data
        :rtype: Iterable
        """
        self.finalize()

        if self._inputs is None:
            self._inputs = locate_files(self.source, input_lists=self.source_list, fail_if_empty=True, default_glob="*.csv", resume_from=self.resume_from)
        self._current_input = self._inputs.pop(0)
        self.session.current_input = self._current_input
        self.logger().info("Reading from: " + str(self.session.current_input))

        if self.annotations_only:
            image = None
            image_name = locate_image(self._current_input)
            if image_name is None:
                # create fake
                image_name = os.path.splitext(os.path.basename(self._current_input))[0] + ".jpg"
            else:
                # strip path
                image_name = os.path.basename(image_name)
            pil_image = Image.new("RGB", (1, 1))
        else:
            image = locate_image(self.session.current_input, suffix=self.suffix)
            image_name = None
            pil_image = None
            if image is None:
                self.logger().warning("No associated image found: %s" % self._current_input)
                return None

        with open(self.session.current_input, "r") as fp:
            reader = csv.DictReader(fp)

            annotations = LocatedObjects()
            for row in reader:
                if "x0" in row:
                    x0 = int(float(row["x0"]))
                    y0 = int(float(row["y0"]))
                    x1 = int(float(row["x1"]))
                    y1 = int(float(row["y1"]))
                else:
                    x0 = int(float(row["x"]))
                    y0 = int(float(row["y"]))
                    w = int(float(row["w"]))
                    h = int(float(row["h"]))
                    x1 = x0 + w - 1
                    y1 = y0 + h - 1
                meta = dict()
                fields = ["score", "label", "label_str", "minrect_w", "minrect_h"]
                for field in fields:
                    if field in row:
                        value = row[field]
                        if len(value) > 0:
                            if field in ["score", "minrect_w", "minrect_h"]:
                                value = float(value)
                            elif field in ["label"]:
                                value = int(value)
                            meta[field] = value
                if "label_str" in row:
                    meta["type"] = row["label_str"]
                poly = None
                if ("poly_x" in row) and ("poly_y" in row):
                    points = []
                    px_list = row["poly_x"].split(",")
                    py_list = row["poly_y"].split(",")
                    for x, y in zip(px_list, py_list):
                        points.append(Point(int(float(x)), int(float(y))))
                    poly = Polygon(*points)

                obj = LocatedObject(x=x0, y=y0, width=x1-x0+1, height=y1-y0+1, meta=meta)
                if poly is not None:
                    obj.set_polygon(poly)
                annotations.append(obj)

            if len(annotations) == 0:
                annotations = None

        self._current_input = None

        yield ObjectDetectionData(source=image, image_name=image_name, image=pil_image, annotation=annotations)
        return None

    def has_finished(self) -> bool:
        """
        Returns whether reading has finished.

        :return: True if finished
        :rtype: bool
        """
        return (self._inputs is not None) and len(self._inputs) == 0
