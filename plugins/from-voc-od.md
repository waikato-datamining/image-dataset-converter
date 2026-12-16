# from-voc-od

* generates: idc.api.ObjectDetectionData

Loads the bounding box from the associated .xml file in PASCAL VOC format.

```
usage: from-voc-od [-h] [-l {DEBUG,INFO,WARNING,ERROR,CRITICAL}]
                   [-N LOGGER_NAME] [-i [INPUT ...]] [-I [INPUT_LIST ...]]
                   [--resume_from RESUME_FROM] [-r IMAGE_REL_PATH]
                   [--ignore_folder] [--annotations_only]

Loads the bounding box from the associated .xml file in PASCAL VOC format.

options:
  -h, --help            show this help message and exit
  -l {DEBUG,INFO,WARNING,ERROR,CRITICAL}, --logging_level {DEBUG,INFO,WARNING,ERROR,CRITICAL}
                        The logging level to use. (default: WARN)
  -N LOGGER_NAME, --logger_name LOGGER_NAME
                        The custom name to use for the logger, uses the plugin
                        name by default (default: None)
  -i [INPUT ...], --input [INPUT ...]
                        Path to the XML file(s) to read; glob syntax is
                        supported; Supported variables: {HOME}, {CWD}, {TMP}
                        (default: None)
  -I [INPUT_LIST ...], --input_list [INPUT_LIST ...]
                        Path to the text file(s) listing the XML files to use;
                        Supported variables: {HOME}, {CWD}, {TMP} (default:
                        None)
  --resume_from RESUME_FROM
                        Glob expression matching the file to resume from,
                        e.g., '*/012345.xml' (default: None)
  -r IMAGE_REL_PATH, --image_rel_path IMAGE_REL_PATH
                        The relative path to use for the 'folder' property to
                        locate the images. (default: None)
  --ignore_folder       Whether to ignore the 'folder' information from the
                        XML when looking for the image. (default: False)
  --annotations_only    Reads only the annotations. (default: False)
```

Available variables:

* `{HOME}`: The home directory of the current user.
* `{CWD}`: The current working directory.
* `{TMP}`: The temp directory.
