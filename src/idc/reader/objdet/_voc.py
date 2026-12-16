import argparse
import os
from typing import List, Iterable, Union

from PIL import Image
from defusedxml import ElementTree
from wai.logging import LOGGING_WARNING
from wai.common.adams.imaging.locateobjects import LocatedObjects, LocatedObject
from seppl.variables import VariableSupporter, variable_list
from seppl.io import locate_files
from kasperl.api import Reader, AnnotationsOnlyReader, add_annotations_only_reader_param
from idc.api import ObjectDetectionData, locate_image


class VOCObjectDetectionReader(Reader, AnnotationsOnlyReader, VariableSupporter):

    def __init__(self, source: Union[str, List[str]] = None, source_list: Union[str, List[str]] = None,
                 image_rel_path: str = None, ignore_folder: bool = None, resume_from: str = None,
                 annotations_only: bool = None, logger_name: str = None, logging_level: str = LOGGING_WARNING):
        """
        Initializes the reader.

        :param source: the filename(s)
        :param source_list: the file(s) with filename(s)
        :param image_rel_path: the relative path to apply to "folder" for locating the images
        :type image_rel_path: str
        :param ignore_folder: whether to ignore the folder value from the XML
        :type ignore_folder: bool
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
        self.image_rel_path = image_rel_path
        self.ignore_folder = ignore_folder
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
        return "from-voc-od"

    def description(self) -> str:
        """
        Returns a description of the reader.

        :return: the description
        :rtype: str
        """
        return "Loads the bounding box from the associated .xml file in PASCAL VOC format."

    def _create_argparser(self) -> argparse.ArgumentParser:
        """
        Creates an argument parser. Derived classes need to fill in the options.

        :return: the parser
        :rtype: argparse.ArgumentParser
        """
        parser = super()._create_argparser()
        parser.add_argument("-i", "--input", type=str, help="Path to the XML file(s) to read; glob syntax is supported; " + variable_list(obj=self), required=False, nargs="*")
        parser.add_argument("-I", "--input_list", type=str, help="Path to the text file(s) listing the XML files to use; " + variable_list(obj=self), required=False, nargs="*")
        parser.add_argument("--resume_from", type=str, help="Glob expression matching the file to resume from, e.g., '*/012345.xml'", required=False)
        parser.add_argument("-r", "--image_rel_path", type=str, help="The relative path to use for the 'folder' property to locate the images.", required=False)
        parser.add_argument("--ignore_folder", action="store_true", help="Whether to ignore the 'folder' information from the XML when looking for the image.", required=False)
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
        self.image_rel_path = ns.image_rel_path
        self.resume_from = ns.resume_from
        self.ignore_folder = ns.ignore_folder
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
        if self.image_rel_path is None:
            self.image_rel_path = ""
        if self.ignore_folder is None:
            self.ignore_folder = False
        if self.annotations_only is None:
            self.annotations_only = False
        self._inputs = None

    def read(self) -> Iterable:
        """
        Loads the data and returns the items one by one.

        :return: the data
        :rtype: Iterable
        """
        if self._inputs is None:
            self._inputs = locate_files(self.source, input_lists=self.source_list, fail_if_empty=True, default_glob="*.xml", resume_from=self.resume_from)
        self._current_input = self._inputs.pop(0)
        self.session.current_input = self._current_input
        self.logger().info("Reading from: " + str(self.session.current_input))

        xml = ElementTree.parse(self.session.current_input)

        if self.annotations_only:
            img = None
            image_name = locate_image(self._current_input)
            if image_name is None:
                # create fake
                image_name = os.path.splitext(os.path.basename(self._current_input))[0] + ".jpg"
            else:
                # strip path
                image_name = os.path.basename(image_name)
            pil_image = Image.new("RGB", (1, 1))
        else:
            parts = [os.path.dirname(self.session.current_input)]
            if len(self.image_rel_path) > 0:
                parts.append(self.image_rel_path)
            if not self.ignore_folder:
                parts.append(xml.findtext("folder"))
            parts.append(xml.findtext("filename"))
            img = os.path.join(*parts)
            image_name = None
            pil_image = None
            if not os.path.exists(img):
                self.logger().warning("Failed to locate image based on information in XML, trying to locate.")
                img = locate_image(self.session.current_input)
                if img is None:
                    self.logger().warning("No corresponding image found for: %s" % self.session.current_input)
                    self._current_input = None
                    return None

        lobjs = LocatedObjects()
        for obj in xml.findall("object"):
            label = obj.findtext("name")

            # Get the bounding box XML element
            bbox = obj.find("bndbox")

            # Get the boundary co-ordinates
            x_min = int(bbox.findtext("xmin"))
            x_max = int(bbox.findtext("xmax"))
            y_min = int(bbox.findtext("ymin"))
            y_max = int(bbox.findtext("ymax"))

            meta = dict()
            meta["type"] = label
            lobj = LocatedObject(x_min, y_min, x_max - x_min + 1, y_max - y_min + 1, **meta)
            lobjs.append(lobj)

        yield ObjectDetectionData(source=str(img), image_name=image_name, image=pil_image, annotation=lobjs)
        return None

    def has_finished(self) -> bool:
        """
        Returns whether reading has finished.

        :return: True if finished
        :rtype: bool
        """
        return (self._inputs is not None) and len(self._inputs) == 0
