from mcp.server.fastmcp  import FastMCP
from datetime import datetime
import asyncio

# Initialize the FastMCP app
mcp = FastMCP("EmployeeLeaveMCP")

# -----------------------------
# Mock Employee Leave Data
# -----------------------------
employees = [
    {
        "EmployeeID": "E001",
        "Name": "Ananya Rao",
        "Department": "Engineering",
        "TotalLeaves": 24,
        "LeavesTaken": 5,
        "RemainingLeaves": 19,
        "LeaveDates": ["2025-01-15", "2025-02-10", "2025-03-21", "2025-04-12", "2025-07-18"],
        "LeaveReason": ["Sick Leave", "Personal Work", "Festival", "Family Function", "Medical"],
    },
    {
        "EmployeeID": "E002",
        "Name": "Rohan Mehta",
        "Department": "Marketing",
        "TotalLeaves": 24,
        "LeavesTaken": 7,
        "RemainingLeaves": 17,
        "LeaveDates": ["2025-02-01", "2025-03-15", "2025-05-02", "2025-06-14", "2025-07-01", "2025-09-10", "2025-10-25"],
        "LeaveReason": ["Casual", "Sick", "Vacation", "Festival", "Personal Work", "Sick", "Diwali"],
    },
    {
        "EmployeeID": "E003",
        "Name": "Priya Sharma",
        "Department": "HR",
        "TotalLeaves": 24,
        "LeavesTaken": 3,
        "RemainingLeaves": 21,
        "LeaveDates": ["2025-03-08", "2025-06-05", "2025-08-21"],
        "LeaveReason": ["Training", "Sick", "Family Event"],
    },
]

public_holidays = [
    {"Date": "2025-01-26", "Holiday": "Republic Day"},
    {"Date": "2025-03-14", "Holiday": "Holi"},
    {"Date": "2025-04-14", "Holiday": "Dr. Ambedkar Jayanti"},
    {"Date": "2025-05-01", "Holiday": "Labour Day"},
    {"Date": "2025-08-15", "Holiday": "Independence Day"},
    {"Date": "2025-10-02", "Holiday": "Gandhi Jayanti"},
    {"Date": "2025-10-21", "Holiday": "Dussehra"},
    {"Date": "2025-10-30", "Holiday": "Diwali"},
    {"Date": "2025-12-25", "Holiday": "Christmas Day"},
]

# -----------------------------
# Utility helper
# -----------------------------
def find_employee(identifier: str):
    """Find employee by ID or Name."""
    for emp in employees:
        if emp["EmployeeID"].lower() == identifier.lower() or emp["Name"].lower() == identifier.lower():
            return emp
    return None

# -----------------------------
# 1️⃣ Tool: Get Leave Balance
# -----------------------------
@mcp.tool("get_leave_balance")
async def get_leave_balance(employee_identifier: str) -> dict:
    """
    Get remaining and total leaves for a given employee (by name or ID).
    """
    emp = find_employee(employee_identifier)
    if not emp:
        return {"error": f"Employee '{employee_identifier}' not found."}
    return {
        "Employee": emp["Name"],
        "EmployeeID": emp["EmployeeID"],
        "TotalLeaves": emp["TotalLeaves"],
        "LeavesTaken": emp["LeavesTaken"],
        "RemainingLeaves": emp["RemainingLeaves"],
    }

# -----------------------------
# 2️⃣ Tool: Get Leave Dates
# -----------------------------
@mcp.tool("get_leave_dates")
async def get_leave_dates(employee_identifier: str) -> dict:
    """
    Get all leave dates and reasons for an employee.
    """
    emp = find_employee(employee_identifier)
    if not emp:
        return {"error": f"Employee '{employee_identifier}' not found."}
    leaves = [{"Date": d, "Reason": r} for d, r in zip(emp["LeaveDates"], emp["LeaveReason"])]
    return {"Employee": emp["Name"], "Leaves": leaves}

# -----------------------------
# 3️⃣ Tool: Apply for Leave
# -----------------------------
@mcp.tool("apply_leave")
async def apply_leave(employee_identifier: str, date: str, reason: str) -> dict:
    """
    Apply for a new leave on the given date for an employee.
    Example: apply_leave("E001", "2025-12-15", "Vacation")
    """
    emp = find_employee(employee_identifier)
    if not emp:
        return {"error": f"Employee '{employee_identifier}' not found."}

    # Validate date
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return {"error": "Invalid date format. Use YYYY-MM-DD."}

    if date in emp["LeaveDates"]:
        return {"error": f"Employee already has leave on {date}."}
    if emp["RemainingLeaves"] <= 0:
        return {"error": f"No remaining leaves available for {emp['Name']}."}

    # Update data
    emp["LeaveDates"].append(date)
    emp["LeaveReason"].append(reason)
    emp["LeavesTaken"] += 1
    emp["RemainingLeaves"] -= 1

    await asyncio.sleep(0.2)  # simulate DB write
    return {
        "message": f"Leave applied successfully for {emp['Name']} on {date}.",
        "RemainingLeaves": emp["RemainingLeaves"],
    }

# -----------------------------
# 4️⃣ Tool: Get Public Holidays
# -----------------------------
@mcp.tool("get_public_holidays")
async def get_public_holidays() -> list:
    """
    Get all public holidays.
    """
    await asyncio.sleep(0.1)
    # print(public_holidays)
    return  public_holidays

# -----------------------------
# Register tools with app
# -----------------------------


# -----------------------------
# Run the server
# -----------------------------
if __name__ == "__main__":
    mcp.run(transport="streamable_http")
