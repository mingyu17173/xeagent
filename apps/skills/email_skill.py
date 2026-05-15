import os
import mimetypes
import aiosmtplib
import imaplib
import email
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from apps.skills.base import BaseSkill
from apps.skills.registry import SkillRegistry
from utils.logger import logger
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.header import decode_header
from email import encoders


class EmailSendArgs(BaseModel):
    """发送邮件参数"""
    to: str = Field(..., description="收件人邮箱地址")
    subject: str = Field(..., description="邮件主题")
    body: str = Field(..., description="邮件正文内容")
    cc: Optional[str] = Field(None, description="抄送人邮箱地址，多个用逗号分隔")
    attachments: Optional[List[str]] = Field(
        None,
        description="附件本地文件绝对路径列表，例如 ['/path/to/report.pdf']"
    )


class EmailReadArgs(BaseModel):
    """读取邮件参数"""
    limit: int = Field(5, description="最近邮件获取数量", ge=1, le=20)
    unread_only: bool = Field(True, description="是否仅获取未读邮件")


@SkillRegistry.register
class EmailSendSkill(BaseSkill):
    """
    邮件发送技能。
    用于向指定用户发送通知、报告或确认信息。
    """
    name: str = "email_send"
    description: str = "当需要向用户发送正式通知、会议邀请或文件摘要时使用。需提供收件人、主题和正文。"
    args_schema: type[BaseModel] = EmailSendArgs

    async def execute_skill(
        self,
        to: str,
        subject: str,
        body: str,
        cc: Optional[str] = None,
        attachments: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        try:
            # 从环境变量或配置中心获取 SMTP 配置，严禁硬编码
            from apps.utils.config import settings
            msg = MIMEMultipart()
            msg['From'] = settings.EMAIL_SENDER
            msg['To'] = to
            if cc:
                msg['Cc'] = cc
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain', 'utf-8'))

            # 附件处理
            attached_files: List[str] = []
            missing_files: List[str] = []
            if attachments:
                for file_path in attachments:
                    if not file_path or not os.path.isfile(file_path):
                        missing_files.append(file_path)
                        logger.warning(f"Attachment not found, skip: {file_path}")
                        continue
                    ctype, encoding = mimetypes.guess_type(file_path)
                    if ctype is None or encoding is not None:
                        ctype = "application/octet-stream"
                    maintype, subtype = ctype.split("/", 1)
                    with open(file_path, "rb") as fp:
                        part = MIMEBase(maintype, subtype)
                        part.set_payload(fp.read())
                    encoders.encode_base64(part)
                    filename = os.path.basename(file_path)
                    part.add_header(
                        "Content-Disposition",
                        f'attachment; filename="{filename}"',
                    )
                    msg.attach(part)
                    attached_files.append(filename)

            # 异步发送
            await aiosmtplib.send(
                msg,
                hostname=settings.SMTP_HOST,
                port=settings.SMTP_PORT,
                username=settings.SMTP_USER,
                password=settings.SMTP_PASSWORD,
                use_tls=True
            )
            logger.info(f"Email sent to {to}, attachments: {attached_files}")
            return {
                "status": "success",
                "message": f"Email successfully sent to {to}",
                "attachments": attached_files,
                "missing_attachments": missing_files,
            }
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return {"status": "error", "message": str(e)}


@SkillRegistry.register
class EmailReadSkill(BaseSkill):
    """
    邮件读取技能。
    用于获取收件箱中的最新邮件，支持提取验证码或重要通知。
    """
    name: str = "email_read"
    description: str = "当用户询问'有没有新邮件'或需要提取注册验证码时使用。返回最近几封邮件的摘要。"
    args_schema: type[BaseModel] = EmailReadArgs

    async def execute_skill(self, limit: int = 5, unread_only: bool = True) -> Dict[str, Any]:
        try:
            from apps.utils.config import settings
            # 注意：IMAP 通常同步阻塞，生产环境建议使用 aioimaplib 或线程池包装
            # 此处为演示逻辑，实际应使用异步 IMAP 库
            mail = imaplib.IMAP4_SSL(settings.IMAP_HOST)
            mail.login(settings.IMAP_USER, settings.IMAP_PASSWORD)
            mail.select("inbox")

            status, messages = mail.search(None, "UNSEEN" if unread_only else "ALL")
            email_ids = messages.split()
            latest_ids = email_ids[-limit:] if len(email_ids) >= limit else email_ids

            emails_data = []
            for eid in latest_ids:
                status, msg_data = mail.fetch(eid, "(RFC822)")
                raw_email = msg_data
                msg = email.message_from_bytes(raw_email)

                subject, encoding = decode_header(msg["Subject"])
                if isinstance(subject, bytes):
                    subject = subject.decode(encoding or 'utf-8')

                emails_data.append({
                    "subject": subject,
                    "from": msg["From"],
                    "date": msg["Date"]
                })

            mail.logout()
            return {"status": "success", "emails": emails_data}
        except Exception as e:
            logger.error(f"Failed to read emails: {e}")
            return {"status": "error", "message": str(e)}
