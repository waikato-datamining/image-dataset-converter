# add-annotations-from-file

* accepts: idc.api.ObjectDetectionData
* generates: idc.api.ObjectDetectionData

Merges the object detection annotations loaded from corresponding files (using the image name) with the ones passing through. Removes existing annotations with the same rectangle first before adding the other annotations.

```
usage: add-annotations-from-file [-h] [-l {DEBUG,INFO,WARNING,ERROR,CRITICAL}]
                                 [-N LOGGER_NAME] [--skip] [-f SUB_FLOW]
                                 [-F {cmdline,file}]

Merges the object detection annotations loaded from corresponding files (using
the image name) with the ones passing through. Removes existing annotations
with the same rectangle first before adding the other annotations.

options:
  -h, --help            show this help message and exit
  -l {DEBUG,INFO,WARNING,ERROR,CRITICAL}, --logging_level {DEBUG,INFO,WARNING,ERROR,CRITICAL}
                        The logging level to use. (default: WARN)
  -N LOGGER_NAME, --logger_name LOGGER_NAME
                        The custom name to use for the logger, uses the plugin
                        name by default (default: None)
  --skip                Disables the plugin, removing it from the pipeline.
                        (default: False)
  -f SUB_FLOW, --sub_flow SUB_FLOW
                        The subflow to use for loading the annotations
                        (reader/filter(s)). (default: None)
  -F {cmdline,file}, --sub_flow_format {cmdline,file}
                        The format of the pipeline. (default: cmdline)
```
