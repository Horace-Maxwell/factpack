"""FactPack: a daily news brief where every story is sourced and every number is checked."""
import warnings

__version__ = "0.10.0"

# trafilatura pulls in urllib3's SOCKS module; its optional-dependency warning is noise for a CLI
warnings.filterwarnings("ignore", message=r"SOCKS support in urllib3")
