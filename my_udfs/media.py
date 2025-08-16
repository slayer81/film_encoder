#
#   Description:    Functions related to media processing, especially video
#   Date:           14 August 2025
#   Version:        1.1
#   Author:         Scott Lutz
#   Contact:        scott (at) entice (dot) ca
#
import subprocess
import json


# Globals
########################################################################################################################
SPACER = ' '
MARKER = '#'
########################################################################################################################


########################################################################################################################
# def get_video_codec(logfile_path: str, path: str):
def get_video_codec(logfile_path: str, obj_dict: dict):
    path = f"{obj_dict['Parent']}/{obj_dict['Filename']}"
    cmd = [
        'ffprobe',
        '-v', 'error',
        '-select_streams', 'v:0',
        '-show_entries', 'stream=codec_name',
        '-of', 'json',
        path
        # f"{obj_dict['Parent']}/{obj_dict['Filename']}"
    ]
    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True
        )
        parsed = json.loads(result.stdout)
        return parsed['streams'][0]['codec_name']
    except Exception as e:
        print(f"Error reading codec for: {path}\n{e}")
        return None
########################################################################################################################

