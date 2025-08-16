#
#   Description:    Scheduled script to re-encode files from x264 to x265 (where applicable) and re-write metadata
#   Date:           14 August 2025
#   Version:        1.1
#   Author:         Scott Lutz
#   Contact:        scott (at) entice (dot) ca
#
import os
import pprint
import json
from pathlib import Path
from datetime import datetime as dt
from datetime import date as ddate
from datetime import timedelta as dtd
from humanize import precisedelta as hpd
from db.query import get_file_info_by_date
from my_udfs.math import human_but_smaller, percentage, percentage_decrease
from my_udfs.nfo import extract_nfo_metadata, find_nfo
from my_udfs.filesystem import get_bin_path, file_event, construct_fs_elements
from my_udfs.media import get_video_codec
from my_udfs.env import load_shell_environment, initial_setup
from my_udfs.logging import logger, premature_exit, encoding_failed, create_notification_content, no_nfo_file
from ffmpeg.encode import encode
# from config import MEDIA_PATH

profile = os.path.join(os.path.expanduser("~"), '.bash_profile')
load_shell_environment(profile)

########################################################################################################################
# Global variables
# FILE_STUB = os.path.basename(__file__).replace('.py', '')
FILE_STUB = Path(__file__).stem
PARENT_NAME = Path(Path(__file__).parent).name
START_TIME = dt.now()
MARKER = '#'
SPACER = ' '
HOME_PATH = os.path.expanduser("~")

# TODAY_DATESTAMP = ddate.today().strftime("%Y-%m-%d")
TODAY_DATESTAMP = '2025-07-16'
YESTERDAY_DATESTAMP = (dt.strptime(TODAY_DATESTAMP, "%Y-%m-%d").date() - dtd(days=1)).strftime("%Y-%m-%d")

# Define Trash Directory
TRASH_DIR = f'{HOME_PATH}/.Trash/'

# Logging Parameters
LOG_DATESTAMP = ddate.today().strftime("%Y-%m-%d")
if FILE_STUB == 'main':
    LOG_DIR = (f'{HOME_PATH}/Logs/ffmpeg/{PARENT_NAME}'
               f'')
else:
    LOG_DIR = f'{HOME_PATH}/Logs/ffmpeg/{PARENT_NAME}/{FILE_STUB}'
LOG_NAME = f'{LOG_DATESTAMP}.log'
LOG_PATH = os.path.join(LOG_DIR, LOG_NAME)

# Create "LOG_DIR" if it doesn't exist
os.makedirs(LOG_DIR, exist_ok=True)

TARGET_CODECS = ['h264', 'h.264', 'x264', 'x.264', 'vp9']
METADATA_CODECS = ['h265', 'h.265', 'x265', 'x.265', 'hevc']
pp = pprint.PrettyPrinter(indent=3)
# End Globals
########################################################################################################################


########################################################################################################################
def main():

    # Get ffmpeg and ffprobe binary paths
    # bin_paths_dict = initial_setup(LOG_PATH, profile)
    bin_paths_dict = initial_setup(LOG_PATH, profile, str(__file__))
    if not all(value is not None for value in bin_paths_dict.values()):
        premature_exit(bin_paths_dict, 'Required binary missing', START_TIME, FILE_STUB)

    # Query db for any objects acquired on target date
    logger(LOG_PATH, 'info', f'Querying database for potential targets')
    movies = get_file_info_by_date(TODAY_DATESTAMP)

    # No targets found, so log this and exit
    if not movies:
        premature_exit(movies, 'No target files found')

    # DB query returned > 0 results
    logger(LOG_PATH, 'info', f'Success! Total target count: {(len(movies))}')

    # Prepare m_dict
    m_dict = {
        'loop_counter': 1,
        'success_counter': 0,
        'failed_list': [],
        'before_size_raw': 0,
        'after_size_raw': 0
    }

    for m in movies:
        ts_now = dt.now()
        logger(LOG_PATH,'info', f'{MARKER * 100}')
        logger(LOG_PATH, 'info', f"Target ({m_dict['loop_counter']} of {len(movies)})")
        # logging.info(f"Processing: {m}")


        ###############################################################
        # Step 1: Append required filesystem elements to our dict
        ###############################################################
        m.update(bin_paths_dict)
        fs_elements = construct_fs_elements(LOG_PATH, m)
        if not isinstance(fs_elements, dict):
            continue
        else:
            m.update(fs_elements)


        ###############################################################
        # Step 2: Locate nfo file and extract required data fields
        ###############################################################
        nfo_data = extract_nfo_metadata(LOG_PATH, m)
        if not isinstance(nfo_data, dict):
            continue
        else:
            m.update(nfo_data)


        ###############################################################
        # Step 3: Probe file for video codec type
        ###############################################################
        codec = get_video_codec(LOG_PATH, m)
        if not codec:
            continue
        else:
            m['codec'] = codec


        ###############################################################
        # Step 4:
        ###############################################################
        # encode(LOG_PATH, TRASH_DIR, bin_paths_dict, m_dict)
        encode(LOG_PATH, TRASH_DIR, m)

        pp.pprint(m)

        ###############################################################
        # Step 3: Encode file
        ###############################################################
        # encode(LOG_PATH, TRASH_DIR, bin_paths_dict, m_dict)


        total_execution_time = hpd(dt.now() - ts_now)
        logger(LOG_PATH, 'info', '{:<62} {:>16}'.format('File processing time:', total_execution_time))
        m_dict['loop_counter'] += 1

    logger(LOG_PATH, 'none', f'{MARKER * 155}\n')
    logger(LOG_PATH, 'info', '{:<42} {:>16}'.format(f'Execution completed. Total runtime: ', hpd(dt.now() - START_TIME)))
    logger(LOG_PATH, 'none', f'{MARKER * 155}\n')
########################################################################################################################


########################################################################################################################
if __name__ == '__main__':
    main()
