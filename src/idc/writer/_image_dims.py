import argparse
import csv
import statistics
import sys
from typing import List

from wai.logging import LOGGING_WARNING

from idc.api import ImageData
from kasperl.api import make_list, StreamWriter
from seppl.variables import VariableSupporter, variable_list


OUTPUT_TYPE_SUMMARY = "summary"
OUTPUT_TYPE_PERIMAGE = "per-image"
OUTPUT_TYPES = [
    OUTPUT_TYPE_SUMMARY,
    OUTPUT_TYPE_PERIMAGE,
]

OUTPUT_FORMAT_TEXT = "text"
OUTPUT_FORMAT_CSV = "csv"
OUTPUT_FORMATS = [
    OUTPUT_FORMAT_TEXT,
    OUTPUT_FORMAT_CSV,
]


class ImageDimensionsWriter(StreamWriter, VariableSupporter):

    def __init__(self, output_file: str = None, output_format: str = None, output_type: str = None,
                 logger_name: str = None, logging_level: str = LOGGING_WARNING):
        """
        Initializes the writer.

        :param output_file: the output file to save the output to
        :type output_file: str
        :param output_format: the format of the output
        :type output_format: str
        :param output_type: how to output the information
        :type output_type: str
        :param logger_name: the name to use for the logger
        :type logger_name: str
        :param logging_level: the logging level to use
        :type logging_level: str
        """
        super().__init__(logger_name=logger_name, logging_level=logging_level)
        self.output_file = output_file
        self.output_format = output_format
        self.output_type = output_type
        self._dims = None

    def name(self) -> str:
        """
        Returns the name of the handler, used as sub-command.

        :return: the name
        :rtype: str
        """
        return "to-image-dims"

    def description(self) -> str:
        """
        Returns a description of the writer.

        :return: the description
        :rtype: str
        """
        return "Records and outputs the image dimensions."

    def _create_argparser(self) -> argparse.ArgumentParser:
        """
        Creates an argument parser. Derived classes need to fill in the options.

        :return: the parser
        :rtype: argparse.ArgumentParser
        """
        parser = super()._create_argparser()
        parser.add_argument("-o", "--output", type=str, help="The file to store the generated information in. " + variable_list(obj=self), required=False, default=None)
        parser.add_argument("-f", "--output_format", choices=OUTPUT_FORMATS, help="The format to output the information in.", default=OUTPUT_FORMAT_TEXT, required=False)
        parser.add_argument("-p", "--output_type", choices=OUTPUT_TYPES, help="The type of information to output.", default=OUTPUT_TYPE_SUMMARY, required=False)
        return parser

    def _apply_args(self, ns: argparse.Namespace):
        """
        Initializes the object with the arguments of the parsed namespace.

        :param ns: the parsed arguments
        :type ns: argparse.Namespace
        """
        super()._apply_args(ns)
        self.output_file = ns.output
        self.output_format = ns.output_format
        self.output_type = ns.output_type

    def accepts(self) -> List:
        """
        Returns the list of classes that are accepted.

        :return: the list of classes
        :rtype: list
        """
        return [ImageData]

    def initialize(self):
        """
        Initializes the processing, e.g., for opening files or databases.
        """
        super().initialize()
        if self.output_format is None:
            self.output_format = OUTPUT_FORMAT_TEXT
        if self.output_type is None:
            self.output_type = OUTPUT_TYPE_SUMMARY
        self._dims = []

    def write_stream(self, data):
        """
        Saves the data one by one.

        :param data: the data to write (single record or iterable of records)
        """
        for item in make_list(data):
            self._dims.append((item.image_name, item.image_width, item.image_height))

    def _output_dims(self):
        """
        Outputs the the collected data.
        """
        if len(self._dims) == 0:
            self.logger().warning("No data collected!")
            return

        # collate data
        data = []
        if self.output_type == OUTPUT_TYPE_PERIMAGE:
            for dim in self._dims:
                if self.output_format == OUTPUT_FORMAT_TEXT:
                    data.append("%s: width=%d height=%d" % (dim[0], dim[1], dim[2]))
                elif self.output_format == OUTPUT_FORMAT_CSV:
                    if len(data) == 0:
                        data.append(["image", "width", "height"])
                    data.append(list(dim))
                else:
                    raise Exception("Unsupported output format: %s" % self.output_format)
        elif self.output_type == OUTPUT_TYPE_SUMMARY:
            widths = []
            heights = []
            for dim in self._dims:
                widths.append(dim[1])
                heights.append(dim[2])
            if self.output_format == OUTPUT_FORMAT_TEXT:
                data.append("# images: %d" % len(widths))
                data.append("min width: %d" % min(widths))
                data.append("max width: %f" % max(widths))
                data.append("avg width: %d" % statistics.mean(widths))
                data.append("min height: %d" % min(heights))
                data.append("max height: %d" % max(heights))
                data.append("avg height: %f" % statistics.mean(heights))
            elif self.output_format == OUTPUT_FORMAT_CSV:
                data.append(["statistic", "value"])
                data.append(["# images", len(widths)])
                data.append(["min width", min(widths)])
                data.append(["max width", max(widths)])
                data.append(["avg width", statistics.mean(widths)])
                data.append(["min height", min(heights)])
                data.append(["max height", max(heights)])
                data.append(["avg height", statistics.mean(heights)])
            else:
                raise Exception("Unsupported output format: %s" % self.output_format)
        else:
            raise Exception("Unsupported output type: %s" % self.output_type)

        use_stdout = self.output_file is None
        path = self.output_file
        if not use_stdout:
            path = self.session.expand_variables(self.output_file)
            self.logger().info("Writing data to: %s" % path)

        if self.output_format == OUTPUT_FORMAT_TEXT:
            if use_stdout:
                for line in data:
                    print(line)
            else:
                with open(path, "w") as f:
                    for line in data:
                        f.write(line)
                        f.write("\n")
        elif self.output_format == OUTPUT_FORMAT_CSV:
            if use_stdout:
                writer = csv.writer(sys.stdout, quoting=csv.QUOTE_NONNUMERIC)
                f = None
            else:
                f = open(path, "w")
                writer = csv.writer(f, quoting=csv.QUOTE_NONNUMERIC)
            writer.writerows(data)
            if f is not None:
                f.close()
        else:
            raise Exception("Unsupported output format: %s" % self.output_format)

    def finalize(self):
        """
        Finishes the processing, e.g., for closing files or databases.
        """
        super().finalize()
        if self._dims is not None:
            self._output_dims()
            self._dims = None
