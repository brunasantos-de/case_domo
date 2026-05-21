# =============================================================================
# SendEmail.py
#
# Função de disparo de e-mail para notificação de erros na pipeline.
#
# Utilizada como callback de falha nas DAGs do Airflow — quando um notebook
# de ingestão falha, o Airflow chama esta função passando o contexto da task.
#
# Implementação atual: stub com print para desenvolvimento local.
# Em produção, substituir pelo envio real via SMTP ou Microsoft Graph API,
# configurando as credenciais no arquivo .env.
#
# Variáveis de ambiente necessárias (produção):
#   - EMAIL_SENDER
#   - EMAIL_PASSWORD
#   - EMAIL_RECIPIENTS
#
# Autor: Bruna Santos
# =============================================================================

import os
import traceback
from dotenv import load_dotenv

load_dotenv()


def send_email(subject: str, body: str, emails: list) -> None:
    try:
        sender = os.getenv("EMAIL_SENDER", "nao_configurado@finbank.com")
        recipients = ", ".join(emails)

        # ── Stub para desenvolvimento local ───────────────────────────────
        # Em produção substituir pelo envio real via SMTP ou Graph API
        print("\n" + "="*55)
        print(f"  📧 NOTIFICACAO DE ERRO — FinBank Pipeline")
        print(f"  De      : {sender}")
        print(f"  Para    : {recipients}")
        print(f"  Assunto : {subject}")
        print(f"  Mensagem: {body}")
        print("="*55)

        # ── Producao (SMTP) ───────────────────────────────────────────────
        # import smtplib
        # from email.mime.text import MIMEText
        # msg = MIMEText(body)
        # msg["Subject"] = subject
        # msg["From"] = sender
        # msg["To"] = recipients
        # with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        #     smtp.login(sender, os.getenv("EMAIL_PASSWORD"))
        #     smtp.sendmail(sender, emails, msg.as_string())

    except Exception as err:
        print(err, type(err), traceback.format_exc())
        raise


def failure_email(context) -> None:
    """
    Callback do Airflow — chamado automaticamente quando uma task falha.
    Mesmo padrão do projeto de referência adaptado para o FinBank.
    """
    try:
        task_instance = context["task_instance"]
        subject = f"[FinBank] Falha na task {task_instance.task_id}"
        body = (
            f"A task {task_instance.task_id} falhou.\n\n"
            f"Data de execucao : {context['execution_date']}\n"
            f"Log              : {task_instance.log_url}\n"
        )
        recipients = os.getenv("EMAIL_RECIPIENTS", "").split(",")
        send_email(subject=subject, body=body, emails=recipients)
    except Exception as err:
        print(err, type(err), traceback.format_exc())
        raise