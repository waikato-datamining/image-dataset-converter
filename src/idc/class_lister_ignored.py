from typing import List, Dict


# classes that we don't want to be listed
def list_classes() -> Dict[str, List[str]]:
    return {
        "seppl.io.Filter": [
        ],
        "seppl.io.Writer": [
            "kasperl.writer.DataCollector",
        ],
    }
