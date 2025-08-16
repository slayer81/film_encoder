#
#   Description:    Functions that deal with environment or system setup
#   Date:           14 August 2025
#   Version:        1.1
#   Author:         Scott Lutz
#   Contact:        scott (at) entice (dot) ca
#
import subprocess
import os
from my_udfs.logging import logger
from my_udfs.filesystem import get_bin_path


# Globals
########################################################################################################################
SPACER = ' '
MARKER = '#'
########################################################################################################################


########################################################################################################################
def load_shell_environment(profile: str):
    # Use subprocess to source the shell profile and print the environment variables
    command = f"source {profile} && env"
    proc = subprocess.Popen(command, stdout=subprocess.PIPE, shell=True, executable="/bin/bash")
    for line in proc.stdout:
        (key, _, value) = line.decode("utf-8").partition("=")
        os.environ[key] = value.strip()
########################################################################################################################


########################################################################################################################
def initial_setup(logfile_path: str, profile: str, script_name: str):
    logger(logfile_path, 'none', f'\n\n{MARKER * 155}\n')
    # logger(logfile_path, 'info', f'Executing script:\t {__file__}')
    logger(logfile_path, 'info', f'Executing script:\t {script_name}')
    logger(logfile_path, 'none', f'{MARKER * 155}\n')

    # Verify local environment dependencies are ready
    ###############################################################################################
    logger(logfile_path, 'info', 'Checking environment dependencies ....')

    # Load path to active shell profile
    logger(logfile_path, 'info', f'Using shell profile:\t {profile}')

    # Get filesystem path of ffmpeg
    ffmpeg_path = str(get_bin_path(logfile_path, 'ffmpeg'))
    logger(logfile_path, 'info', '{:>20}\t {:<}'.format('Path to ffmpeg binary:', ffmpeg_path))

    # Get filesystem path of ffprobe
    ffprobe_path = str(get_bin_path(logfile_path, 'ffprobe'))
    logger(logfile_path, 'info', '{:>20}\t {:<}'.format('Path to ffprobe binary:', ffprobe_path))
    ###############################################################################################
    # Local environment checks completed

    logger(logfile_path, 'none', f'{MARKER * 155}\n')
    return {'ffmpeg_bin': ffmpeg_path, 'ffprobe_bin': ffprobe_path}
########################################################################################################################

