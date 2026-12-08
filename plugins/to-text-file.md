# to-text-file

* accepts: seppl.AnyData

Applies the specified data formatter to the incoming data and stores the result in the specified text file. Any other variables will get expanded in the data formatter output as well.

```
usage: to-text-file [-h] [-l {DEBUG,INFO,WARNING,ERROR,CRITICAL}]
                    [-N LOGGER_NAME] [--skip] [-f DATA_FORMATTER] -o FILE [-a]
                    [-d] [-H HEADER]

Applies the specified data formatter to the incoming data and stores the
result in the specified text file. Any other variables will get expanded in
the data formatter output as well.

options:
  -h, --help            show this help message and exit
  -l {DEBUG,INFO,WARNING,ERROR,CRITICAL}, --logging_level {DEBUG,INFO,WARNING,ERROR,CRITICAL}
                        The logging level to use. (default: WARN)
  -N LOGGER_NAME, --logger_name LOGGER_NAME
                        The custom name to use for the logger, uses the plugin
                        name by default (default: None)
  --skip                Disables the plugin, removing it from the pipeline.
                        (default: False)
  -f DATA_FORMATTER, --data_formatter DATA_FORMATTER
                        The data formatter to apply (default: df-simple-
                        string)
  -o FILE, --output_file FILE
                        The file to write the data to; Supported variables:
                        {HOME}, {CWD}, {TMP}, {INPUT_PATH}, {INPUT_NAMEEXT},
                        {INPUT_NAMENOEXT}, {INPUT_EXT}, {INPUT_PARENT_PATH},
                        {INPUT_PARENT_NAME} (default: None)
  -a, --append          Whether to append the file rather than overwrite it.
                        (default: False)
  -d, --delete_on_initialize
                        Whether to remove any existing file when initializing
                        the writer. (default: False)
  -H HEADER, --header HEADER
                        The header string to output before the first item is
                        being output or when not appending (default: None)
```

Available variables:

* `{HOME}`: The home directory of the current user.
* `{CWD}`: The current working directory.
* `{TMP}`: The temp directory.
* `{INPUT_PATH}`: The directory part of the current input, i.e., `/some/where` of input `/some/where/file.txt`.
* `{INPUT_NAMEEXT}`: The name (incl extension) of the current input, i.e., `file.txt` of input `/some/where/file.txt`.
* `{INPUT_NAMENOEXT}`: The name (excl extension) of the current input, i.e., `file` of input `/some/where/file.txt`.
* `{INPUT_EXT}`: The extension of the current input (incl dot), i.e., `.txt` of input `/some/where/file.txt`.
* `{INPUT_PARENT_PATH}`: The directory part of the parent directory of the current input, i.e., `/some` of input `/some/where/file.txt`.
* `{INPUT_PARENT_NAME}`: The name of the parent directory of the current input, i.e., `where` of input `/some/where/file.txt`.
* `{METADATA:FIELD}`: expands to the value of the meta-data field `FIELD`
