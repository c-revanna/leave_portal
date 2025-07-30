# Python Modules
from abc import ABCMeta

import re
import traceback
import sys
import inspect
import json
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import socket
import smtplib
import getpass
import threading
import inspect
import json


from types import SimpleNamespace
SYNA_domain = '@synaptics.com'


class Namespace(SimpleNamespace):
    """Namespace class to update/reset/get msg from SimpleNamespace."""
    MAIL_DATA_KEYS = ["checkout_directory", "runtest", "testbed", "conditions", "driver_load_info", "network_log"]

    def __init__(self):
        """Initialize the SimpleNamespace."""
        super(Namespace, self).__init__()
        setattr(self, "cli", (" ".join([sys.executable] + sys.argv)))

    def update(self, configs):
        """Updating Namespace with given configs.

        Args:
            configs (t.Dict[str, t.Any]): configs to be updated to ns.
        """
        for key, value in configs.items():
            if hasattr(self, key):
                setattr(self, key, value)

    def reset(self):
        """Resetting all the field of ns to default values."""
        for key in self.MAIL_DATA_KEYS:
            setattr(self, key, "NA")

    def get_msg(self, msgtext: str) -> str:
        """Getting msg with all ns info.

        Args:
            msgtext (str): msg_text from the user.

        Returns:
            str: mail msg with ns info.
        """
        current_stack_trace = (
            "\n".join([f"{_.filename} ({_.lineno}) {_.function}\n{_.code_context[0].strip()}" for _ in (inspect.stack())[:6] if _.code_context is not None][::-1]))
        data_info = ('\n'.join(f'<b>{key.title()}</b> - {json.dumps(value, indent=4)}' for key, value in self.__dict__.items()))
        return f"{msgtext}\n\n{data_info}\n\n<b>CURRENT_STACK_TRACE</b>:\n{current_stack_trace}"


test_data = Namespace()
test_data.reset()


def send_email_o(to, fromemail, subject, msgtext, imgs=None, cc_addr=None):
    """Sends an email.

    Args:
         to - a list of email addresses to send the message to
         fromemail - the email of the sender
         subject - duh!
         msgtext - duh!
         imgs - image files to attach. UNTESTED.
    """
    try:
        if to is None:
            to_user = getpass.getuser()
            to = [to_user if re.search("@", to_user) else to_user + SYNA_domain]
        elif not isinstance(to, list):
            to = [to]

        if isinstance(cc_addr, list):
            cc = cc_addr
        elif cc_addr is not None:
            cc = [cc_addr if re.search("@", cc_addr) else cc_addr + SYNA_domain]

        for email in to:
            if len(email) < 3:
                raise RuntimeError("Please enter a valid send to email address for sending email (not %s)" % to)
        if fromemail is None:
            fromemail = getpass.getuser()
        if len(fromemail) < 3:
            raise RuntimeError("Please enter a valid from email address for sending email (not %s)" % fromemail)
        if len(subject) < 3:
            raise RuntimeError("Please enter a subject string for sending email")

        fromemail = fromemail if re.search("@", fromemail) else fromemail + SYNA_domain

        header = '<font color="silver">** Automated Mail - do not reply to this mail **</font>' \
                 '<br>Dear Manager,<br><br>'
        footer = '<br><br>Thanks,<br>Leave portal developer.<br>' \
                 '<font color="silver">Reach out Leave portal development team for any issues</font>'

        if fromemail.startswith('sat'):
            subject = 'SAT on {} - {}'.format(socket.gethostname().split(".")[0], subject)
        else:
            subject = subject.splitlines()[0].strip()

        msg = MIMEMultipart()
        msg['Subject'] = subject
        msg['From'] = fromemail
        msg['To'] = ", ".join(to)
        if cc_addr:
            msg['CC'] = ", ".join(list(set(cc)))
        msgtext = re.sub(r'\n', '<br>', msgtext)
        msgtext = re.sub(r'\s', '&nbsp;', msgtext)
        msg.attach(MIMEText('%s%s%s' % (header, msgtext, footer), _subtype='html'))

        if imgs:
            for img_file in imgs:
                # Probably only works for images.....
                fp = open(img_file, 'rb')
                img = MIMEImage(fp.read())
                fp.close()
                msg.attach(img)

        s = smtplib.SMTP('synaptics-com.mail.protection.outlook.com', timeout=30)
        to_list = to + cc if cc_addr else to
        s.sendmail(fromemail, to_list, msg.as_string())
        s.quit()

    except Exception:
        err = "Some Exception in Sending email. Please Check. Continuing....\n\n%s" % "".join(traceback.format_exception(sys.exc_info()[0], sys.exc_info()[1], sys.exc_info()[2]))
        print(err)
        pass


class EMailClientMeta(ABCMeta):
    """EmailClient Meta Class."""

    _instance = {}

    def __call__(cls, *args, **kwargs):
        """Call Magic Method."""
        if cls not in cls._instance:
            cls._instance[cls] = super().__call__(*args, **kwargs)
        return cls._instance[cls]


class EmailClient(metaclass=EMailClientMeta):
    """DVTSAT's Email client."""

    def __init__(self, logger=None, to_addr=None, cc_addr=None, project_name=None):
        """Init the DVTSAT's Email client."""
        # self.logger = logger 
        self.to_addr = to_addr
        self.cc_addr = cc_addr or []
        self.notification_list = []
        # self.logger.log("DVTSAT's EmailClient Initialized..")

    def send_email(self, to, fromemail, subject, msgtext, imgs=None, cc_addr=None, **kwargs):
        """Sends an email in a thread, so that main process need not wait."""
        if kwargs:
            test_data.update(kwargs)
        stripcolor = re.compile(r'\x1B\[[0-?]*[ -/]*[@-~]')
        msg = stripcolor.sub("", msgtext) if isinstance(msgtext, str) else msgtext
        # msg = test_data.get_msg(msgtext)
        if True:
            t1 = threading.Thread(target=send_email_o, args=(to or self.to_addr, fromemail, subject, msg, imgs, (cc_addr or []) + self.cc_addr + self.notification_list))
            t1.start()


def init_email_client(user_name, cc_addr):
    """Initialize email client."""
    EmailClient(dvtLogger, user_name, cc_addr)

def send_email(*args, **kwargs):
    """Send email client interface."""

    emailClient = EmailClient()
    emailClient.send_email(*args, **kwargs)


def _main():
    send_email([getpass.getuser()], getpass.getuser(), "test 2 with from", "body of test 2")
    send_email([getpass.getuser()], None, "test 1 with no from", "body of test 1")
    # send_email(None,'sat',"SAT::running tests?","just checking",None,"dhineshkumar.sekar@broadcom.com")


if __name__ == '__main__':
    _main()

