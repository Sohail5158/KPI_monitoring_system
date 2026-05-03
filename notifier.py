def send_email(to_addr: str, subject: str, body: str):
    # simulation (for portfolio)
    print("\n=== 📧 EMAIL ALERT (SIMULATED) ===")
    print("To:", to_addr)
    print("Subject:", subject)
    print(body)
    print("=== END EMAIL ===\n")

def send_slack(channel: str, message: str):
    # simulation (for portfolio)
    print("\n=== 💬 SLACK ALERT (SIMULATED) ===")
    print("Channel:", channel)
    print(message)
    print("=== END SLACK ===\n")