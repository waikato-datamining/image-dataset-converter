# to-image-dims

* accepts: idc.api.ImageData

Records and outputs the image dimensions.

```
usage: to-image-dims [-h] [-l {DEBUG,INFO,WARNING,ERROR,CRITICAL}]
                     [-N LOGGER_NAME] [--skip] [-o OUTPUT] [-f {text,csv}]
                     [-p {summary,per-image}]

Records and outputs the image dimensions.

options:
  -h, --help            show this help message and exit
  -l {DEBUG,INFO,WARNING,ERROR,CRITICAL}, --logging_level {DEBUG,INFO,WARNING,ERROR,CRITICAL}
                        The logging level to use. (default: WARN)
  -N LOGGER_NAME, --logger_name LOGGER_NAME
                        The custom name to use for the logger, uses the plugin
                        name by default (default: None)
  --skip                Disables the plugin, removing it from the pipeline.
                        (default: False)
  -o OUTPUT, --output OUTPUT
                        The file to store the generated information in.
                        Supported variables: {HOME}, {CWD}, {TMP} (default:
                        None)
  -f {text,csv}, --output_format {text,csv}
                        The format to output the information in. (default:
                        text)
  -p {summary,per-image}, --output_type {summary,per-image}
                        The type of information to output. (default: summary)
```

Available variables:

* `{HOME}`: The home directory of the current user.
* `{CWD}`: The current working directory.
* `{TMP}`: The temp directory.
