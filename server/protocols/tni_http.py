import requests
import logging

from models import FlagStatus, SubmitResult

logger = logging.getLogger(__name__)

RESPONSES = {
    FlagStatus.QUEUED: ['timeout', 'game not started', 'try again later', 'game over', 'is not up',
                        'no such flag'],
    FlagStatus.ACCEPTED: ['submitted successfully'],
    FlagStatus.REJECTED: ['bad', 'wrong', 'expired', 'unknown', 'your own',
                          'too old', 'not in database', 'already submitted', 'invalid flag'],
}
# The RuCTF checksystem adds a signature to all correct flags. It returns
# "invalid flag" verdict if the signature is invalid and "no such flag" verdict if
# the signature is correct but the flag was not found in the checksystem database.
#
# The latter situation happens if a checker puts the flag to the service before putting it
# to the checksystem database. We should resent the flag later in this case.


TIMEOUT = 5


def submit_flags(flags, config):
    for listflag in flags:
        r = requests.post(config['SYSTEM_URL'],
                        headers={'Authorization': "Bearer "+config['SYSTEM_TOKEN']},
                        json={"flag":listflag.flag}, timeout=TIMEOUT)
        response = r.json()['message'].strip()
        if response == 'Flag submitted successfully':
            found_status = FlagStatus.ACCEPTED
        else:
            found_status = FlagStatus.REJECTED

        yield SubmitResult(listflag.flag, found_status, response)