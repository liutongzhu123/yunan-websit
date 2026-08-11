#!/usr/bin/env python3
"""
云安华通官网 - 联系表单邮件发送服务
接收 contact.html 提交的表单数据，通过 SMTP 发送邮件通知。

部署方式：python3 mailer.py （监听 127.0.0.1:8765）
Nginx 反向代理：/api/contact → http://127.0.0.1:8765/
"""

import json
import os
import smtplib
import sys
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs

# ── 日志 ──
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
log = logging.getLogger('mailer')

# ── 配置 ──
CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mailer_config.json')

def load_config():
    """加载 SMTP 配置"""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

config = load_config()

SMTP_HOST = config.get('smtp_host', 'smtp.qq.com')
SMTP_PORT = config.get('smtp_port', 465)
SMTP_USER = config.get('smtp_user', '')
SMTP_PASS = config.get('smtp_pass', '')
SMTP_SSL  = config.get('smtp_ssl', True)
TO_EMAIL  = config.get('to_email', 'sales@yunanht.com')
FROM_EMAIL = config.get('from_email', SMTP_USER)
PORT = int(config.get('port', 8765))


def send_email(form_data):
    """发送邮件通知"""
    company     = form_data.get('company', [''])[0].strip()
    position    = form_data.get('position', [''])[0].strip()
    name        = form_data.get('name', [''])[0].strip()
    phone       = form_data.get('phone', [''])[0].strip()
    description = form_data.get('description', [''])[0].strip()

    subject = f'【云安华通官网】新咨询 — {company or "未知公司"} — {name}'

    html_body = f'''
    <html>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background:#f5f5f5; padding:40px 0;">
    <table width="100%" cellpadding="0" cellspacing="0">
      <tr><td align="center">
        <table width="600" cellpadding="0" cellspacing="0" style="background:#fff; border-radius:12px; overflow:hidden; box-shadow:0 2px 24px rgba(0,0,0,0.08);">
          <!-- Header -->
          <tr>
            <td style="background:linear-gradient(135deg,#0B1121,#1a2050); padding:32px 40px; text-align:center;">
              <div style="font-size:20px; font-weight:700; color:#00d4ff;">云安华通 · 新客户咨询</div>
              <div style="font-size:13px; color:rgba(255,255,255,0.5); margin-top:6px;">官网联系表单提交</div>
            </td>
          </tr>
          <!-- Body -->
          <tr><td style="padding:32px 40px;">
            <table width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;">
              <tr>
                <td style="padding:12px 0; border-bottom:1px solid #f0f0f0; color:#666; font-size:14px; width:100px;">企业名称</td>
                <td style="padding:12px 0; border-bottom:1px solid #f0f0f0; color:#1a1a1a; font-size:14px; font-weight:600;">{company}</td>
              </tr>
              <tr>
                <td style="padding:12px 0; border-bottom:1px solid #f0f0f0; color:#666; font-size:14px;">联系人</td>
                <td style="padding:12px 0; border-bottom:1px solid #f0f0f0; color:#1a1a1a; font-size:14px; font-weight:600;">{name}{' / ' + position if position else ''}</td>
              </tr>
              <tr>
                <td style="padding:12px 0; border-bottom:1px solid #f0f0f0; color:#666; font-size:14px;">联系电话</td>
                <td style="padding:12px 0; border-bottom:1px solid #f0f0f0; color:#1a1a1a; font-size:14px; font-weight:600;">{phone}</td>
              </tr>
              <tr>
                <td style="padding:12px 0; border-bottom:1px solid #f0f0f0; color:#666; font-size:14px; vertical-align:top;">需求描述</td>
                <td style="padding:12px 0; border-bottom:1px solid #f0f0f0; color:#333; font-size:14px; line-height:1.7;">{description}</td>
              </tr>
            </table>
          </td></tr>
          <!-- Footer -->
          <tr>
            <td style="background:#fafafa; padding:20px 40px; text-align:center;">
              <div style="font-size:12px; color:#999;">此邮件由云安华通官网自动发送 · 请勿回复</div>
              <div style="font-size:12px; color:#bbb; margin-top:4px;">北京云安华通科技有限公司 · sales@yunanht.com</div>
            </td>
          </tr>
        </table>
      </td></tr>
    </table>
    </body>
    </html>
    '''

    msg = MIMEMultipart('alternative')
    msg['Subject'] = subject
    msg['From'] = FROM_EMAIL
    msg['To'] = TO_EMAIL
    msg.attach(MIMEText(html_body, 'html', 'utf-8'))

    try:
        if SMTP_SSL:
            server = smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=15)
        else:
            server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15)
            server.starttls()
        server.login(SMTP_USER, SMTP_PASS)
        server.sendmail(FROM_EMAIL, TO_EMAIL, msg.as_string())
        server.quit()
        log.info(f'邮件发送成功 → {TO_EMAIL} | 主题: {subject}')
        return True, None
    except smtplib.SMTPAuthenticationError:
        log.error('SMTP 认证失败，请检查邮箱账号/授权码')
        return False, 'SMTP 认证失败'
    except smtplib.SMTPConnectError:
        log.error(f'无法连接 SMTP 服务器 {SMTP_HOST}:{SMTP_PORT}')
        return False, '无法连接 SMTP 服务器'
    except Exception as e:
        log.error(f'邮件发送异常: {e}')
        return False, str(e)


class ContactHandler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')

        # 解析表单数据（支持 URL-encoded 和 JSON）
        content_type = self.headers.get('Content-Type', '')
        if 'application/json' in content_type:
            form_data = json.loads(body)
            # 转换为 formsubmit.co 兼容格式
            parsed = {k: [str(v)] for k, v in form_data.items()}
        else:
            parsed = parse_qs(body)

        success, error = send_email(parsed)

        self.send_response(200 if success else 500)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()

        if success:
            response = {'success': True, 'message': '您的需求已提交成功，我们将尽快与您联系！'}
        else:
            response = {'success': False, 'message': f'提交失败，请稍后重试或直接致电 400-038-0805。错误: {error}'}

        self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))

    def log_message(self, format, *args):
        log.info(f'HTTP {args[0]} {args[1]} {args[2]}')


def main():
    if not SMTP_USER or not SMTP_PASS:
        log.error('❌ mailer_config.json 未配置或 SMTP 信息为空，无法启动')
        log.error('请先编辑 mailer_config.json 填入 SMTP 信息，再启动服务')
        sys.exit(1)

    server = HTTPServer(('127.0.0.1', PORT), ContactHandler)
    log.info(f'✅ 邮件服务已启动 → http://127.0.0.1:{PORT}/')
    log.info(f'   发件地址: {FROM_EMAIL}')
    log.info(f'   收件地址: {TO_EMAIL}')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log.info('邮件服务已停止')
        server.server_close()


if __name__ == '__main__':
    main()
