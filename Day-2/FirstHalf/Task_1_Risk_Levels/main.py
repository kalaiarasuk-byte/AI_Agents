
from risk_registry import execute_tool

def main():
    print("===== RISK LEVEL TOOL TESTING =====")

    # 1. READ tool - Auto execute
    print("\n1. READ TOOL")
    result = execute_tool(
        "search_customer",
        {"customer_id": 101}
    )
    print(result)

    # 2. WRITE tool - Execute and log
    print("\n2. WRITE TOOL")
    result = execute_tool(
        "update_phone",
        {
            "customer_id": 101,
            "phone": "9876543210"
        }
    )
    print(result)

    # 3. DELETE_SEND tool - Approval required
    print("\n3. DELETE TOOL - Without Approval")
    result = execute_tool(
        "delete_customer",
        {"customer_id": 101}
    )
    print(result)

    # 4. DELETE_SEND tool - With Approval
    print("\n4. DELETE TOOL - With Approval")
    result = execute_tool(
        "delete_customer",
        {"customer_id": 101},
        approved=True
    )
    print(result)

    # 5. READ invoice
    print("\n5. READ INVOICE")
    result = execute_tool(
        "read_invoice",
        {"invoice_id": 501}
    )
    print(result)

    # 6. WRITE ticket
    print("\n6. CREATE TICKET")
    result = execute_tool(
        "create_ticket",
        {
            "customer_id": 101,
            "issue": "Login problem"
        }
    )
    print(result)

    # 7. DELETE_SEND refund
    print("\n7. REFUND - Without Approval")
    result = execute_tool(
        "refund_payment",
        {"payment_id": 201}
    )
    print(result)

    # 8. READ export report
    print("\n8. EXPORT REPORT")
    result = execute_tool(
        "export_report",
        {"report_type": "sales"}
    )
    print(result)


if __name__ == "__main__":
    main()
