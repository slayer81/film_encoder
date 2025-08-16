#
#   Description:    Functions related to logging and error reporting
#   Date:           5 August 2025
#   Version:        1.0
#   Author:         Scott Lutz
#   Contact:        scott (at) entice (dot) ca
#
import sys
from datetime import datetime as dt, datetime
from humanize import precisedelta as hpd
from my_udfs.math import human_but_smaller as hbs


# Globals
########################################################################################################################
SPACER = ' '
MARKER = '#'
########################################################################################################################


########################################################################################################################
def no_nfo_file(logfile_path: str):
    logger(logfile_path, 'failure', f'{SPACER * 3} {MARKER * 45}')
    logger(logfile_path, 'failure', f'{SPACER * 3} *** NO FOUND NFO FILE! ***')
    logger(logfile_path, 'failure', f'{SPACER * 3} *** Skipping ***')
    logger(logfile_path, 'failure', f'{SPACER * 3} {MARKER * 45}')
########################################################################################################################


########################################################################################################################
def create_notification_content(file_stub: str, log_name: str, total_count: int, failed_list: list, body_str: str):
    msg_title = f'({dt.now().strftime("%H:%M")})\t{file_stub.replace("_", " ")}'
    message_content_list = [msg_title]
    msg_body = ''

    if len(failed_list) > 0:
        msg_subtitle = f'FAILED to encode {len(failed_list)} of {total_count} files'
        msg_body += f'Filenames in log: "{log_name}"\n'
    else:
        msg_subtitle = f'All {total_count} files were encoded successfully'

    msg_body += f'{body_str}'
    message_content_list.extend([msg_subtitle, body_str])

    if len(message_content_list) == 3:
        message_content = '|'.join(message_content_list)
    else:
        message_content = f' Automator Task Completed With Errors | Check Log File For More Detail | {log_name} '
    return message_content
########################################################################################################################


########################################################################################################################
def encoding_failed(logfile_path: str, message: str):
    logger(logfile_path, 'failure', f'{SPACER * 3}')
    logger(logfile_path, 'failure', f'{SPACER * 6} *** ENCODING FAILED ***')
    logger(logfile_path, 'failure', f'{SPACER * 3} *** RESPONSE:\t {message}')
    logger(logfile_path, 'failure', f'{SPACER * 6} *** CLEANING UP ***')
    logger(logfile_path, 'failure', f'{SPACER * 3}')
########################################################################################################################


########################################################################################################################
def premature_exit(logfile_path: str, data, reason, start_time: datetime, file_stub: str):
    logger(logfile_path, 'failure', f' *** EXITING ***')
    logger(logfile_path, 'failure', f' *** {reason.upper()} ***')
    logger(logfile_path, 'info', f'{MARKER * 102}')

    execution_time = hpd(dt.now() - start_time)
    msg_title = f'({dt.now().strftime("%H:%M")})\t{file_stub.replace("_", " ")}'
    message_content = f' Automator Task Completed | {msg_title} | {reason}\nTotal runtime: {hbs(execution_time)} '
    logger(logfile_path, 'info', f'Display Notification data:\t"{message_content[20:]}"...')
    logger(logfile_path, 'info', '{:<62} {:>16}'.format(f'Execution completed. Total runtime:', hbs(execution_time)))
    logger(logfile_path, 'none', f'{MARKER * 140}\n')
    print(message_content)

    # Make sure to flush stdout to ensure immediate output
    sys.stdout.flush()
    exit(0)
########################################################################################################################


########################################################################################################################
def logger(logfile_path: str, status: str, data: str):
    status_list = ['none', 'info', 'success', 'warning', 'failure']
    if status.lower() not in status_list:
        status_key = 'UNKNOWN'
    else:
        status_key = status.upper()

    # Write to logfile
    with open(logfile_path, "a") as log_pipe:
        log_timestamp = dt.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        if status_key == 'NONE':
            log_data = data
        else:
            log_data = '{:23} || {:^7} || {:<80}\n'.format(log_timestamp, status_key, data)
        log_pipe.write(f'{log_data}')
########################################################################################################################

