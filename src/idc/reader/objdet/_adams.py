import argparse
import os.path
from typing import List, Iterable, Union

from PIL import Image
from wai.logging import LOGGING_WARNING
from wai.common.adams.imaging.locateobjects import LocatedObjects
from wai.common.file.report import loadf
from seppl.variables import VariableSupporter, variable_list
from seppl.io import locate_files
from kasperl.api import Reader, AnnotationsOnlyReader, add_annotations_only_reader_param
from idc.api import ObjectDetectionData, locate_image


class AdamsObjectDetectionReader(Reader, AnnotationsOnlyReader, VariableSupporter):

    def __init__(self, source: Union[str, List[str]] = None, source_list: Union[str, List[str]] = None,
                 prefix: str = "Object.", resume_from: str = None, annotations_only: bool = None,
                 logger_name: str = None, logging_level: str = LOGGING_WARNING):
        """
        Initializes the reader.

        :param source: the filename(s)
        :param source_list: the file(s) with filename(s)
        :param prefix: the field name prefix to use for locating bbox/polygon definitions in the report files
        :type prefix: str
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
        self.prefix = prefix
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
        return "from-adams-od"

    def description(self) -> str:
        """
        Returns a description of the reader.

        :return: the description
        :rtype: str
        """
        return "Loads the bounding box and/or polygon definitions from the associated .report file."

    def _create_argparser(self) -> argparse.ArgumentParser:
        """
        Creates an argument parser. Derived classes need to fill in the options.

        :return: the parser
        :rtype: argparse.ArgumentParser
        """
        parser = super()._create_argparser()
        parser.add_argument("-i", "--input", type=str, help="Path to the report file(s) to read; glob syntax is supported; " + variable_list(obj=self), required=False, nargs="*")
        parser.add_argument("-I", "--input_list", type=str, help="Path to the text file(s) listing the report files to use; " + variable_list(obj=self), required=False, nargs="*")
        parser.add_argument("--resume_from", type=str, help="Glob expression matching the file to resume from, e.g., '*/012345.report'", required=False)
        parser.add_argument("-p", "--prefix", metavar="PREFIX", type=str, default="Object.", help="The field prefix in the .report files that identifies bbox/polygon object definitions", required=False)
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
        self.prefix = ns.prefix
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
        if self.prefix is None:
            raise Exception("No prefix defined!")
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
            self._inputs = locate_files(self.source, input_lists=self.source_list, fail_if_empty=True, default_glob="*.report", resume_from=self.resume_from)
        self._current_input = self._inputs.pop(0)
        self.session.current_input = self._current_input
        self.logger().info("Reading from: " + str(self.session.current_input))
        report = loadf(self._current_input)
        annotations = LocatedObjects.from_report(report, self.prefix)

        meta = dict()
        for field in report:
            if field.name.startswith(self.prefix):
                continue
            meta[field.to_parseable_string()] = report.get_value(field)
        if len(meta) == 0:
            meta = None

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
            image = locate_image(self._current_input)
            image_name = None
            pil_image = None
            if image is None:
                self.logger().warning("No associated image found: %s" % self._current_input)
                self._current_input = None
                return None

        self._current_input = None
        yield ObjectDetectionData(source=image, image_name=image_name, image=pil_image, annotation=annotations, metadata=meta)
        return None

    def has_finished(self) -> bool:
        """
        Returns whether reading has finished.

        :return: True if finished
        :rtype: bool
        """
        return (self._inputs is not None) and len(self._inputs) == 0

    def finalize(self):
        """
        Finishes the reading, e.g., for closing files or databases.
        """
        if self._current_input is not None:
            super().finalize()
            self._current_input = None
