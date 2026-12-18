

def search_customer(customer_id):
    return f"Customer {customer_id} found"


def update_phone(customer_id, phone):
    return f"Phone updated for customer {customer_id}"


def delete_customer(customer_id):
    return f"Customer {customer_id} deleted"


def send_email(to, body):
    return f"Email sent to {to}"


def read_invoice(invoice_id):
    return f"Invoice {invoice_id} details retrieved"


def create_ticket(customer_id, issue):
    return f"Ticket created for customer {customer_id}"


def refund_payment(payment_id, amount):
    return f"Refund of {amount} processed for {payment_id}"


def export_report(report_name):
    return f"Report {report_name} exported"


tool_registry = {

    "search_customer": {
        "fn": search_customer,
        "risk": "READ"
    },

    "update_phone": {
        "fn": update_phone,
        "risk": "WRITE"
    },

    "delete_customer": {
        "fn": delete_customer,
        "risk": "DELETE_SEND"
    },

    "send_email": {
        "fn": send_email,
        "risk": "DELETE_SEND"
    },

    "read_invoice": {
        "fn": read_invoice,
        "risk": "READ"
    },

    "create_ticket": {
        "fn": create_ticket,
        "risk": "WRITE"
    },

    "refund_payment": {
        "fn": refund_payment,
        "risk": "DELETE_SEND"
    },

    "export_report": {
        "fn": export_report,
        "risk": "READ"
    }
}

audit_log = []
notifications = []

def execute_tool(name, args, approved=False):

    # Check tool exists
    if name not in tool_registry:
        return "Error: Unknown tool"

    tool = tool_registry[name]

    risk = tool["risk"]

    # DELETE_SEND requires approval
    if risk == "DELETE_SEND" and not approved:

        message = (
            f"Approval required: {name} "
            "was not executed."
        )

        audit_log.append(message)

        print(message)

        return {
            "status": "approval_required",
            "message": message
        }

    # Validate arguments
    try:
        # READ tools execute automatically
        if risk == "READ":

            result = tool["fn"](**args)

            audit_log.append({
                "tool": name,
                "risk": risk,
                "result": result
            })

            return result

        # WRITE tools execute and notify
        elif risk == "WRITE":

            result = tool["fn"](**args)

            log_message = {
                "tool": name,
                "risk": risk,
                "result": result
            }

            audit_log.append(log_message)

            notification = (
                f"Notification: {name} executed successfully."
            )

            notifications.append(notification)

            print(notification)

            return result

        # DELETE_SEND executes only after approval
        elif risk == "DELETE_SEND" and approved:

            result = tool["fn"](**args)

            audit_log.append({
                "tool": name,
                "risk": risk,
                "approved": True,
                "result": result
            })

            return result

    except TypeError as error:

        return f"Error: Invalid arguments - {error}"

    return "Error: Invalid risk level"


if __name__ == "__main__":

    print("REGISTERED TOOLS")
    print("=" * 45)

    for name, tool in tool_registry.items():
        print(f"{name}: {tool['risk']}")

    print("\nTESTING EXECUTION")

    print(
        execute_tool(
            "search_customer",
            {"customer_id": 101}
        )
    )

    print(
        execute_tool(
            "update_phone",
            {"customer_id": 101, "phone": "9876543210"}
        )
    )

    print(
        execute_tool(
            "delete_customer",
            {"customer_id": 101}
        )
    )
