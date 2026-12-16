import argparse
from typing import List

from wai.logging import LOGGING_WARNING

from kasperl.writer import DataCollector
from seppl import Plugin, split_args, Initializable, init_initializable
from seppl.io import BatchFilter, Reader, Writer, MultiFilter, execute
from kasperl.api import make_list, flatten_list, PIPELINE_FORMATS, PIPELINE_FORMAT_CMDLINE, load_pipeline
from idc.api import ObjectDetectionData
from idc.registry import available_readers, available_filters


class AddAnnotationsFromFile(BatchFilter):
    """
    Converts all annotation bounds into box regions.
    """

    def __init__(self, sub_flow: str = None, sub_flow_format: str = None,
                 logger_name: str = None, logging_level: str = LOGGING_WARNING):
        """
        Initializes the filter.

        :param sub_flow: the command-line/pipeline file with the reader/filter(s) to execute
        :type sub_flow: str
        :param sub_flow_format: the format the sub_flow is in
        :type sub_flow_format: str
        :param logger_name: the name to use for the logger
        :type logger_name: str
        :param logging_level: the logging level to use
        :type logging_level: str
        """
        super().__init__(logger_name=logger_name, logging_level=logging_level)
        self.sub_flow = sub_flow
        self.sub_flow_format = sub_flow_format
        self._sub_flow = None
        self._reader = None
        self._filter = None
        self._writer = None
        self._data = None

    def name(self) -> str:
        """
        Returns the name of the handler, used as sub-command.

        :return: the name
        :rtype: str
        """
        return "add-annotations-from-file"

    def description(self) -> str:
        """
        Returns a description of the handler.

        :return: the description
        :rtype: str
        """
        return "Merges the object detection annotations loaded from corresponding files (using the image name) with the ones passing through. Removes existing annotations with the same rectangle first before adding the other annotations."

    def _create_argparser(self) -> argparse.ArgumentParser:
        """
        Creates an argument parser. Derived classes need to fill in the options.

        :return: the parser
        :rtype: argparse.ArgumentParser
        """
        parser = super()._create_argparser()
        parser.add_argument("-f", "--sub_flow", type=str, default=None, help="The subflow to use for loading the annotations (reader/filter(s)).")
        parser.add_argument("-F", "--sub_flow_format", choices=PIPELINE_FORMATS, default=PIPELINE_FORMAT_CMDLINE, help="The format of the pipeline.")
        return parser

    def _apply_args(self, ns: argparse.Namespace):
        """
        Initializes the object with the arguments of the parsed namespace.

        :param ns: the parsed arguments
        :type ns: argparse.Namespace
        """
        super()._apply_args(ns)
        self.sub_flow = ns.sub_flow
        self.sub_flow_format = ns.sub_flow_format

    def accepts(self) -> List:
        """
        Returns the list of classes that are accepted.

        :return: the list of classes
        :rtype: list
        """
        return [ObjectDetectionData]

    def generates(self) -> List:
        """
        Returns the list of classes that get produced.

        :return: the list of classes
        :rtype: list
        """
        return [ObjectDetectionData]

    def _parse_sub_flow(self) -> List[Plugin]:
        """
        Parses the sub-flow and returns the list of plugins it represents.
        Raises an exception in case of an invalid sub-flow.

        :return: the list of plugins
        :rtype: list
        """
        from seppl import args_to_objects

        # split command-line into valid plugin subsets
        valid = dict()
        valid.update(available_readers())
        valid.update(available_filters())
        pipeline = load_pipeline(self.sub_flow, self.sub_flow_format, logger=self.logger())
        args = split_args(pipeline, list(valid.keys()))
        return args_to_objects(args, valid, allow_global_options=False)

    def initialize(self):
        """
        Initializes the processing, e.g., for opening files or databases.
        """
        super().initialize()

        if self.sub_flow is None:
            self._sub_flow = []
        else:
            self._sub_flow = self._parse_sub_flow()

        if len(self._sub_flow) > 0:
            self._reader = None
            self._filter = None
            filters = []
            for plugin in self._sub_flow:
                if isinstance(plugin, Reader):
                    if self._reader is None:
                        self._reader = plugin
                    else:
                        raise Exception("More than one reader defined in sub-flow!")
                elif isinstance(plugin, BatchFilter):
                    filters.append(plugin)
                elif isinstance(plugin, Writer):
                    raise Exception("No writers are allowed: %s" % plugin.name())
            if len(filters) == 1:
                self._filter = filters[0]
            elif len(filters) > 1:
                self._filter = MultiFilter(filters=filters)

        if self._reader is None:
            raise Exception("No reader defined in sub-flow!")
        else:
            self._reader.session = self.session
            if isinstance(self._reader, Initializable):
                init_initializable(self._reader, "reader")
        if self._filter is not None:
            self._filter.session = self.session
            if isinstance(self._filter, Initializable):
                init_initializable(self._filter, "filter")
        self._writer = DataCollector()

        self._data = None

    def _do_process(self, data):
        """
        Processes the data record(s).

        :param data: the record(s) to process
        :return: the potentially updated record(s)
        """
        result = []

        # load annotations
        if self._data is None:
            self._data = dict()
            self.logger().info("Executing pipeline to load annotations...")
            execute(self._reader, self._filter, self._writer, self.session)
            if self._writer.data is not None:
                for item in self._writer.data:
                    self._data[item.image_name] = item
                self.logger().info("Load %d annotations with pipeline" % len(self._data))
            else:
                self.logger().warning("Failed to load annotations with pipeline?")

        for item in make_list(data):
            if (item.image_name in self._data) and (self._data[item.image_name].has_annotation()):
                self.logger().info("Adding annotations: %s" % item.image_name)
                item_new = item.duplicate()
                ann_new = item_new.annotation
                item_add = self._data[item.image_name]
                ann_add = item_add.annotation
                for obj_add in ann_add:
                    # remove objects with the same rectangle first
                    to_remove = []
                    for obj_new in ann_new:
                        if obj_new.get_rectangle() == obj_add.get_rectangle():
                            to_remove.append(obj_new)
                    for obj_new in to_remove:
                        ann_new.remove(obj_new)
                    # add object
                    if obj_add in ann_new:
                        ann_new.remove(obj_add)
                    ann_new.append(obj_add)
                result.append(item_new)
            else:
                self.logger().warning("No annotations to add: %s" % item.image_name)
                result.append(item)

        return flatten_list(result)
