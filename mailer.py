import os
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Tuple, Optional
from config import Config

logger = logging.getLogger(__name__)

class MailService:
    """
    Enterprise Email Notification Service
    - Dispatches recruiter decision emails to candidate's registered email address
    - Supports all hiring statuses: Shortlisted, Interview, Rejected, Under Review
    - Supports live SMTP servers (Gmail, Office365, SendGrid, custom corporate relays)
    - Gracefully falls back to logged mode when SMTP server credentials are not configured
    """

    def __init__(self):
        self.reload_config()

    def reload_config(self):
        """Reloads SMTP configuration from runtime environment/Config."""
        self.smtp_server = Config.SMTP_SERVER
        self.smtp_port = Config.SMTP_PORT
        self.use_tls = Config.SMTP_USE_TLS
        self.username = Config.SMTP_USERNAME
        self.password = Config.SMTP_PASSWORD
        self.sender = Config.MAIL_DEFAULT_SENDER or "recruitment@airesume.com"

    @property
    def is_configured(self) -> bool:
        """Returns True if live SMTP host and credentials are provided."""
        return bool(self.smtp_server and self.username and self.password)

    def test_connection(self, test_recipient: Optional[str] = None) -> Tuple[bool, str]:
        """
        Validates SMTP server credentials and optionally sends a test ping email.
        Returns: (success: bool, message: str)
        """
        self.reload_config()
        if not self.is_configured:
            return False, "SMTP is not fully configured. Please specify SMTP Server, Username, and Password."

        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=12) as server:
                if self.use_tls:
                    server.starttls()
                server.login(self.username, self.password)

                if test_recipient and "@" in test_recipient:
                    msg = MIMEMultipart()
                    msg["Subject"] = "🧪 TalentAI Screener - SMTP Test Verification"
                    msg["From"] = self.sender
                    msg["To"] = test_recipient
                    body = (
                        "Hello!\n\n"
                        "This is a verified test email sent from the TalentAI Cloud Resume Screening Platform.\n"
                        "Your SMTP configuration is operational and connected.\n\n"
                        f"Server: {self.smtp_server}:{self.smtp_port}\n"
                        f"Sender: {self.sender}\n"
                    )
                    msg.attach(MIMEText(body, "plain"))
                    server.sendmail(self.sender, [test_recipient], msg.as_string())
                    return True, f"SMTP handshake verified and test email successfully delivered to {test_recipient}!"

            return True, f"Successfully connected and authenticated with SMTP server ({self.smtp_server}:{self.smtp_port})."
        except Exception as e:
            logger.error(f"SMTP connection test failed: {e}")
            return False, f"SMTP connection failed: {e}"

    def send_decision_email(
        self,
        candidate_email: str,
        candidate_name: str,
        job_title: str,
        status: str,
        job_department: str = "Engineering",
        company_name: str = "TalentAI Screener"
    ) -> Tuple[bool, str, str]:
        """
        Sends an automated status decision notification to the candidate's registered email.
        Supports: Shortlisted, Interview, Rejected, Under Review.
        Returns: (success: bool, status_code: "SENT" | "LOGGED" | "FAILED", details: str)
        """
        self.reload_config()

        if not candidate_email or "@" not in candidate_email:
            msg = f"Cannot send email: Candidate has no valid registered email address ({candidate_email})."
            logger.warning(msg)
            return False, "FAILED", msg

        # Normalize decision status
        status_norm = status.strip()
        status_lower = status_norm.lower()

        if "shortlist" in status_lower:
            theme_color = "#10b981"
            badge_label = "Shortlisted"
            badge_color = "#10b981"
            subject = f"🎉 Congratulations! You have been Shortlisted for {job_title} at {company_name}"
            headline = f"Congratulations, {candidate_name}!"
            summary = (
                f"We are delighted to inform you that after our AI-powered evaluation and recruitment team review, "
                f"your application for the position of <strong>{job_title}</strong> has been <strong>SHORTLISTED</strong>!"
            )
            next_steps = [
                f"Our talent acquisition team will contact you shortly at this email address (<strong>{candidate_email}</strong>).",
                "You will receive your technical evaluation schedule and interview meeting invite.",
                "Please keep a copy of your uploaded resume and any project portfolio links handy."
            ]
        elif "interview" in status_lower:
            theme_color = "#4f46e5"
            badge_label = "Interview Scheduled"
            badge_color = "#4f46e5"
            subject = f"📅 Interview Invitation: Next Steps for {job_title} at {company_name}"
            headline = f"Interview Invitation for {candidate_name}"
            summary = (
                f"Thank you for applying for the position of <strong>{job_title}</strong> at {company_name}. "
                f"Our recruitment committee was impressed with your qualifications and would like to invite you for an interview round."
            )
            next_steps = [
                f"Our HR coordinator will email your interview calendar invite to <strong>{candidate_email}</strong>.",
                "The discussion will cover technical problem-solving, architectural concepts, and your hands-on experience.",
                "If you need to reschedule or have special accommodations, simply reply to this email."
            ]
        elif "reject" in status_lower or "closed" in status_lower:
            theme_color = "#64748b"
            badge_label = "Application Update"
            badge_color = "#ef4444"
            subject = f"Update regarding your application for {job_title} at {company_name}"
            headline = f"Application Update: {job_title}"
            summary = (
                f"Thank you for your interest in joining {company_name} and for taking the time to apply for the position of "
                f"<strong>{job_title}</strong> ({job_department}).<br><br>"
                f"After careful review of your profile alongside our current requisition needs, our team has decided to move forward "
                f"with other candidates whose experience more closely matches the immediate requirements for this role."
            )
            next_steps = [
                "Your profile and resume will remain safely archived in our talent database.",
                "If another opportunity matching your skillset opens in the future, our recruiting team will proactively reach out.",
                "We truly appreciate your interest in our team and wish you all the best in your career pursuits."
            ]
        else: # Under Review / Default
            theme_color = "#f59e0b"
            badge_label = "Under Review"
            badge_color = "#f59e0b"
            subject = f"Application Status: {job_title} is Under Review at {company_name}"
            headline = f"Application Under Review"
            summary = (
                f"This is a confirmation that your application for <strong>{job_title}</strong> ({job_department}) "
                f"is currently <strong>UNDER ACTIVE REVIEW</strong> by our talent acquisition team."
            )
            next_steps = [
                "Our AI screening pipeline has evaluated your skills and qualifications.",
                "The hiring manager is reviewing profiles in this batch.",
                f"Any status changes or interview decisions will be emailed directly to <strong>{candidate_email}</strong>."
            ]

        # Plain Text Body
        steps_text = "\n".join(f"- {s.replace('<strong>', '').replace('</strong>', '')}" for s in next_steps)
        text_body = f"""Dear {candidate_name},

{headline}

{summary.replace('<strong>', '').replace('</strong>', '').replace('<br>', chr(10))}

Status: {badge_label}
Position: {job_title} ({job_department})
Candidate Registered Email: {candidate_email}

Next Steps:
{steps_text}

Best regards,
Talent Acquisition Team
{company_name}
Automated Cloud Recruitment via Microsoft Azure
"""

        # HTML Email Body
        steps_html = "".join(f"<li style='margin-bottom: 8px;'>{s}</li>" for s in next_steps)
        html_body = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #f8fafc; color: #1e293b; margin: 0; padding: 20px; }}
    .email-container {{ max-width: 600px; margin: 0 auto; background: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 15px rgba(0,0,0,0.06); border: 1px solid #e2e8f0; }}
    .email-header {{ background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); color: #ffffff; padding: 28px; text-align: center; border-bottom: 4px solid {theme_color}; }}
    .email-header h1 {{ margin: 0; font-size: 22px; font-weight: 700; color: #ffffff; }}
    .badge-status {{ display: inline-block; background-color: {badge_color}; color: #ffffff; padding: 6px 14px; border-radius: 20px; font-weight: bold; font-size: 12px; margin-bottom: 12px; text-transform: uppercase; letter-spacing: 0.05em; }}
    .email-body {{ padding: 30px; line-height: 1.6; font-size: 15px; }}
    .job-card {{ background: #f1f5f9; border-left: 4px solid {theme_color}; padding: 15px 20px; border-radius: 6px; margin: 20px 0; }}
    .job-card strong {{ color: #0f172a; font-size: 15px; }}
    .steps-box {{ background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 8px; padding: 18px 22px; margin: 20px 0; }}
    .steps-box h3 {{ margin-top: 0; color: #1e40af; font-size: 15px; margin-bottom: 10px; }}
    .steps-box ul {{ margin: 0; padding-left: 20px; color: #1e3a8a; }}
    .email-footer {{ background: #f8fafc; padding: 20px 30px; text-align: center; font-size: 12px; color: #64748b; border-top: 1px solid #e2e8f0; }}
  </style>
</head>
<body>
  <div class="email-container">
    <div class="email-header">
      <span class="badge-status">{badge_label}</span>
      <h1>{headline}</h1>
    </div>
    
    <div class="email-body">
      <p>Dear <strong>{candidate_name}</strong>,</p>
      
      <p>{summary}</p>
      
      <div class="job-card">
        <strong>Position:</strong> {job_title}<br>
        <strong>Department:</strong> {job_department}<br>
        <strong>Decision:</strong> <span style="color: {badge_color}; font-weight: bold;">{badge_label}</span>
      </div>
      
      <div class="steps-box">
        <h3>📋 Hiring Process Information</h3>
        <ul>
          {steps_html}
        </ul>
      </div>
      
      <p>You can also log in to your <a href="{Config.PORT}" style="color: #4f46e5; text-decoration: underline;">Applicant Dashboard</a> anytime to view real-time status updates.</p>
      
      <p style="margin-top: 25px;">Best regards,<br>
      <strong>Talent Acquisition Team</strong><br>
      {company_name}<br>
      <span style="font-size: 12px; color: #64748b;">Powered by Microsoft Azure Cloud Architecture</span></p>
    </div>
    
    <div class="email-footer">
      <p>This automated decision notice was dispatched to registered candidate: <strong>{candidate_email}</strong></p>
    </div>
  </div>
</body>
</html>"""

        # 1. Live SMTP Transmission if credentials exist
        if self.is_configured:
            try:
                msg = MIMEMultipart("alternative")
                msg["Subject"] = subject
                msg["From"] = self.sender
                msg["To"] = candidate_email
                msg.attach(MIMEText(text_body, "plain"))
                msg.attach(MIMEText(html_body, "html"))

                with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=12) as server:
                    if self.use_tls:
                        server.starttls()
                    server.login(self.username, self.password)
                    server.sendmail(self.sender, [candidate_email], msg.as_string())

                success_msg = f"Live decision email ({status_norm}) successfully sent to {candidate_email} via SMTP ({self.smtp_server})."
                logger.info(f"[+] {success_msg}")
                return True, "SENT", success_msg
            except Exception as e:
                err_msg = f"Live SMTP transmission to {candidate_email} failed: {e}. Falling back to simulation log."
                logger.error(f"[-] {err_msg}")
                # Fall through to simulation log

        # 2. Simulated/Development Mode Log
        log_msg = (
            f"\n{'='*70}\n"
            f" [SIMULATED EMAIL DISPATCH] DECISION NOTIFICATION: {badge_label.upper()}\n"
            f"{'='*70}\n"
            f" To:       {candidate_name} <{candidate_email}>\n"
            f" Subject:  {subject}\n"
            f" Role:     {job_title} ({job_department})\n"
            f" Status:   {badge_label} (Delivered to system logs)\n"
            f" Note:     To transmit real emails to inboxes, configure live SMTP credentials.\n"
            f"{'='*70}\n"
        )
        print(log_msg)
        return True, "LOGGED", f"Decision email ({badge_label}) generated and logged for {candidate_email} (Simulated mode)."

    def send_shortlist_email(
        self,
        candidate_email: str,
        candidate_name: str,
        job_title: str,
        job_department: str = "Engineering",
        company_name: str = "TalentAI Screener"
    ) -> Tuple[bool, str]:
        """Backwards compatible alias for shortlist decisions."""
        sent_ok, code, msg = self.send_decision_email(
            candidate_email=candidate_email,
            candidate_name=candidate_name,
            job_title=job_title,
            status="Shortlisted",
            job_department=job_department,
            company_name=company_name
        )
        return sent_ok, msg

# Global singleton
mail_service = MailService()
