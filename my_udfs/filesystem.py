#
#   Description:    Handling filesystem operations or file-related actions
#   Date:           16 August 2025
#   Version:        1.4
#   Author:         Scott Lutz
#   Contact:        scott (at) entice (dot) ca
#

from __future__ import annotations
from pathlib import Path
from typing import TypedDict, Any, Optional, Iterable, Iterator, Mapping, Sequence
import shutil
import subprocess
import os

try:
    # Preserve your project logger if present
    from my_udfs.logging import logger  # type: ignore
except Exception:  # pragma: no cover
    logger = None  # fallback

__all__ = [
    "ConstructFsElementsData",
    "construct_fs_elements",
    "file_event",
    "get_bin_path",
    "get_fs_objects"
]


########################################################################################################################
class ConstructFsElementsData(TypedDict):
    Root: str
    Filename: str
    Parent: str
    file_ext: str
    file_full_path: str
    file_stem: str
########################################################################################################################


########################################################################################################################
class FsElements(TypedDict):
    encoder_archive: str
    file_full_path: str
    file_stem: str
    file_ext: str
    temp_file: str
########################################################################################################################


# Globals
########################################################################################################################
SPACER = ' '
MARKER = '#'
########################################################################################################################


########################################################################################################################
def file_event(logfile_path: str, source: str, destination: str, action: str):
    try:
        shutil.move(source, destination)
        logger(logfile_path, 'success', f'{SPACER * 3} File {action}d successfully')
        return 0
    except Exception as e:
        logger(logfile_path, 'failure', f'{SPACER * 3} *** FAILED TO {action.upper()} FILE ***')
        logger(logfile_path, 'failure', f'{SPACER * 3} *** RESPONSE:\t {str(e)}')
        return 1
########################################################################################################################


########################################################################################################################
def get_bin_path(logfile_path: str, binary: str):
    command = f'which {binary}'    # Get filesystem path

    bin_path = subprocess.run(
        command, shell=True, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    ).stdout.decode('utf-8').strip()
    return bin_path
########################################################################################################################


########################################################################################################################
def get_fs_objects(logfile_path: str, source_dir: str):

    print('{:<28}{:<60}'.format('Action:', 'Fetching source filesystem objects'))
    logger(logfile_path, 'info', '{:<28}{:<60}'.format('Action:', 'Fetching source filesystem objects'))
    objects = []
    try:
        objects = os.listdir(source_dir)
        objects = [o for o in objects if not o.endswith('.DS_Store')]
    except Exception as e:
        print(f'Error reading source filesystem:\t {str(e)}')
        logger(logfile_path, 'failure', f'{SPACER * 3} *** FAILED TO READ SOURCE FILESYSTEM ***')
        logger(logfile_path, 'failure', f'{SPACER * 3} *** RESPONSE:\t {str(e)}')

    if not objects:
        # This is the end
        print('{:<28}"{:<60}"'.format('No file system objects fetched....  Exiting...', ''))
        # logger(logfile_path, 'info', '{:<28}{:<60}'.format('No file system objects fetched....  Exiting...', ''))
        logger(logfile_path, 'failure', f'{SPACER * 3} *** NO FILESYSTEM OBJECTS FETCHED. EXITING. ***')
    return objects
########################################################################################################################


########################################################################################################################
def construct_fs_elements(logfile_path: str, data: ConstructFsElementsData):
    """
    Construct various filesystem-related elements from input data.

    Parameters
    ----------
    logfile_path : str
        Path to the logfile
    data : dict
        Dictionary containing at least:
            - Parent   (str): The directory containing the file
            - Filename (str): The name of the file

    Returns
    -------
    dict
        Dictionary containing:
            - file_full_path : str  # Full path to the file
            - file_stem      : str  # Filename without extension
            - file_ext       : str  # File extension (with dot)
            - temp_file      : str  # Full path to a temporary version of the file
    """

    # Use pathlib to extract the volume name parts, else use ARCHIVE_FAIL_OVER_DIR
    # Assemble the volume name with safety checks
    p = Path(data['Root'])
    if len(p.parts) >= 3:
        volume = str(p.parts[0] + p.parts[1] + '/' + p.parts[2])
        encoder_archive = os.path.join(volume, '_Encoder_Archive')
    else:
        encoder_archive = '/Volumes/Primary/_Encoder_Archive'

    file_full_path = f"{data['Parent']}/{data['Filename']}"
    file_stem = Path(file_full_path).stem
    file_ext = Path(file_full_path).suffix
    temp_file = f"{data['Parent']}/{file_stem}.TEMP{file_ext}"

    fs_dict: FsElements = {
        'encoder_archive': encoder_archive,
        'file_full_path': file_full_path,
        'file_stem': file_stem,
        'file_ext': file_ext,
        'temp_file': temp_file
    }
    return fs_dict
########################################################################################################################


########################################################################################################################

########################################################################################################################
