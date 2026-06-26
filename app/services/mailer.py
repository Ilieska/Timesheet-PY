from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType

from app.config.config import settings

conf = ConnectionConfig(
    MAIL_USERNAME=settings.mail.MAIL_USERNAME,
    MAIL_PASSWORD=settings.mail.MAIL_PASSWORD,
    MAIL_FROM=settings.mail.MAIL_FROM,
    MAIL_FROM_NAME=settings.mail.MAIL_FROM_NAME,
    MAIL_SERVER=settings.mail.MAIL_SERVER,
    MAIL_PORT=settings.mail.MAIL_PORT,
    MAIL_STARTTLS=settings.mail.MAIL_STARTTLS,
    MAIL_SSL_TLS=settings.mail.MAIL_SSL_TLS,
    USE_CREDENTIALS=settings.mail.USE_CREDENTIALS,
    VALIDATE_CERTS=settings.mail.VALIDATE_CERTS,
)


async def send_password_reset_email(
    email: str,
    first_name: str,
    reset_link: str,
) -> None:
    body = f"""
        <!doctype html>
        <html lang="mk">
        <head>
            <meta charset="UTF-8" />
            <title>Reset Password</title>
        </head>
        <body
            style="
            margin: 0;
            padding: 0;
            background-color: #f5f5f5;
            font-family: Arial, Helvetica, sans-serif;
            "
        >
            <table
            width="100%"
            cellpadding="0"
            cellspacing="0"
            border="0"
            bgcolor="#f5f5f5"
            >
            <tr>
                <td align="center" style="padding: 40px 20px">
                <table
                    width="700"
                    cellpadding="0"
                    cellspacing="0"
                    border="0"
                    style="background: #ffffff; border-radius: 8px; padding: 50px"
                >
                    <tr>
                    <td style="font-size: 28px; color: #4b4f58; padding-bottom: 30px">
                        Здраво {first_name},
                    </td>
                    </tr>

                    <tr>
                    <td
                        style="
                        font-size: 18px;
                        line-height: 1.6;
                        color: #4b4f58;
                        padding-bottom: 40px;
                        "
                    >
                        Овој емаил го добивате бидејќи побаравте ресетирање на лозинката
                        за вашата сметка.
                    </td>
                    </tr>

                    <tr>
                    <td align="center" style="padding-bottom: 50px">
                        <a
                        href="{reset_link}"
                        style="
                            display: inline-block;
                            padding: 18px 50px;
                            background: linear-gradient(90deg, #4787fd, #4a47fd);
                            color: #ffffff;
                            text-decoration: none;
                            font-size: 22px;
                            font-weight: bold;
                            border-radius: 40px;
                        "
                        >
                        РЕСЕТИРАЈ ЛОЗИНКА
                        </a>
                    </td>
                    </tr>

                    <tr>
                    <td
                        style="
                        font-size: 18px;
                        line-height: 1.6;
                        color: #4b4f58;
                        padding-bottom: 30px;
                        "
                    >
                        Овој линк за ресетирање на лозинката ќе истече за 15 минути.
                    </td>
                    </tr>

                    <tr>
                    <td
                        style="
                        font-size: 18px;
                        line-height: 1.6;
                        color: #4b4f58;
                        padding-bottom: 40px;
                        "
                    >
                        Доколку вие не побаравте ресетирање на лозинката, не е потребно
                        да преземате дополнителни активности.
                    </td>
                    </tr>

                    <tr>
                    <td style="font-size: 18px; color: #4b4f58; padding-bottom: 40px">
                        Со почит,<br />
                    </td>
                    </tr>

                    <tr>
                    <td>
                        <hr style="border: none; border-top: 1px solid #dddddd" />
                    </td>
                    </tr>

                    <tr>
                    <td
                        style="
                        padding-top: 30px;
                        font-size: 16px;
                        line-height: 1.6;
                        color: #888888;
                        "
                    >
                        Ако имате потешкотии при кликање на копчето „Ресетирај лозинка“,
                        копирајте ја следната адреса и вметнете ја во вашиот веб
                        прелистувач:
                    </td>
                    </tr>

                    <tr>
                    <td
                        style="
                        padding-top: 30px;
                        font-size: 16px;
                        line-height: 1.6;
                        color: #888888;
                        "
                    >
                        <a
                        href="{reset_link}"
                        style="color: #4a78ff; word-break: break-all"
                        >
                        {reset_link}
                        </a>
                    </td>
                    </tr>
                </table>
                </td>
            </tr>
            </table>
        </body>
        </html>
        """

    message = MessageSchema(
        subject="Reset your password",
        recipients=[email],
        body=body,
        subtype=MessageType.html,
    )

    await FastMail(conf).send_message(message)
