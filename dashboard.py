
import streamlit as st
import csv
import os
import io
from datetime import date, timedelta

st.set_page_config(
    page_title="LabPulse",
    page_icon="🔬",
    layout="wide"
)

# FILE NAMES
EQUIPMENT_FILE = "equipment.txt"
CALIBRATION_FILE = "calibration.txt"
FAULT_FILE = "faults.txt"
MAINTENANCE_FILE = "maintenance.txt"
STATUS_FILE = "status.txt"


# DATA FUNCTIONS
def read_records(filename):
    records = []

    if os.path.exists(filename):
        with open(filename, "r", newline="", encoding="utf-8") as file:
            records = list(csv.reader(file))

    return records


def save_record(filename, record):
    with open(filename, "a", newline="", encoding="utf-8") as file:
        csv.writer(file).writerow(record)


def write_records(filename, records):
    with open(filename, "w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerows(records)


def make_csv(records):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerows(records)
    return output.getvalue()


# LOAD DATA
equipment = read_records(EQUIPMENT_FILE)
calibrations = read_records(CALIBRATION_FILE)
faults = read_records(FAULT_FILE)
maintenance = read_records(MAINTENANCE_FILE)
status_records = read_records(STATUS_FILE)

# REMOVE DUPLICATE EQUIPMENT IDs
unique_equipment = {}

for item in equipment:
    if len(item) >= 3:
        unique_equipment[item[0]] = item

equipment = list(unique_equipment.values())

# LOAD EQUIPMENT STATUS
statuses = {}

for item in status_records:
    if len(item) >= 2:
        statuses[item[0]] = item[1]

for item in equipment:
    statuses.setdefault(item[0], "Operational")


def update_status_file():
    write_records(
        STATUS_FILE,
        [[key, value] for key, value in statuses.items()]
    )


# SIDEBAR NAVIGATION
st.sidebar.title("🔬 LabPulse")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Equipment",
        "Add New Equipment",
        "Delete Equipment",
        "Update Equipment Status",
        "Calibration",
        "Add Calibration",
        "Fault Reports",
        "Add Fault Report",
        "Maintenance",
        "Add Maintenance",
        "Maintenance History",
        "Download Reports"
    ]
)


# 1. DASHBOARD
if page == "Dashboard":

    st.title("🔬 Welcome to LabPulse")
    st.subheader("Electronics Laboratory Monitoring System")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Equipment", len(equipment))
    col2.metric("Calibration Records", len(calibrations))
    col3.metric("Fault Reports", len(faults))
    col4.metric("Maintenance Records", len(maintenance))

    st.divider()
    st.subheader("📊 Equipment Status Summary")

    operational = sum(
        1 for x in equipment
        if statuses.get(x[0]) == "Operational"
    )

    under_maintenance = sum(
        1 for x in equipment
        if statuses.get(x[0]) == "Under Maintenance"
    )

    fault_reported = sum(
        1 for x in equipment
        if statuses.get(x[0]) == "Fault Reported"
    )

    total = len(equipment)

    st.write(f"🟢 Operational: {operational}")
    st.progress(operational / total if total else 0)

    st.write(f"🟠 Under Maintenance: {under_maintenance}")
    st.progress(under_maintenance / total if total else 0)

    st.write(f"🔴 Fault Reported: {fault_reported}")
    st.progress(fault_reported / total if total else 0)

    st.divider()
    st.subheader("📅 Calibration Alerts")

    today = date.today()
    alert_found = False

    for record in calibrations:
        if len(record) >= 3:
            try:
                next_date = date.fromisoformat(record[2])

                if next_date < today:
                    st.error(
                        f"{record[0]}: Calibration overdue ({record[2]})"
                    )
                    alert_found = True

                elif next_date <= today + timedelta(days=30):
                    st.warning(
                        f"{record[0]}: Calibration due soon ({record[2]})"
                    )
                    alert_found = True

            except ValueError:
                pass

    if not alert_found:
        st.success("No overdue or upcoming calibration records found.")

    st.divider()
    st.subheader("🔧 Recent Maintenance")

    if maintenance:
        for record in reversed(maintenance[-5:]):
            st.write("🔬 " + " | ".join(record))
    else:
        st.info("No maintenance records available.")


# 2. EQUIPMENT SEARCH
elif page == "Equipment":

    st.title("🔬 Equipment Management")

    search_text = st.text_input(
        "🔍 Search by Equipment ID or Name"
    )

    selected_status = st.selectbox(
        "Filter by Status",
        ["All", "Operational", "Under Maintenance", "Fault Reported"]
    )

    filtered = []

    for item in equipment:

        current_status = statuses.get(item[0], "Operational")

        matches_search = (
            search_text.lower() in item[0].lower()
            or search_text.lower() in item[1].lower()
        )

        matches_status = (
            selected_status == "All"
            or selected_status == current_status
        )

        if matches_search and matches_status:
            filtered.append((item, current_status))

    st.write(f"Found {len(filtered)} equipment record(s)")

    if filtered:

        for item, current_status in filtered:

            with st.expander(f"{item[0]} - {item[1]}"):

                st.write("Equipment ID:", item[0])
                st.write("Equipment Name:", item[1])
                st.write("Category:", item[2])
                st.write("Current Status:", current_status)

    else:
        st.warning("No matching equipment found.")


# 3. ADD EQUIPMENT
elif page == "Add New Equipment":

    st.title("➕ Add New Equipment")

    with st.form("equipment_form"):

        equipment_id = st.text_input("Equipment ID")
        name = st.text_input("Equipment Name")
        category = st.text_input("Category")

        submitted = st.form_submit_button("Add Equipment")

    if submitted:

        equipment_id = equipment_id.strip()
        name = name.strip()
        category = category.strip()

        if not equipment_id or not name or not category:
            st.error("Please fill in all fields.")

        elif any(x[0] == equipment_id for x in equipment):
            st.error("Equipment ID already exists.")

        else:

            save_record(
                EQUIPMENT_FILE,
                [equipment_id, name, category]
            )

            statuses[equipment_id] = "Operational"
            update_status_file()

            st.success("Equipment added successfully!")
            st.rerun()


# 4. DELETE EQUIPMENT
elif page == "Delete Equipment":

    st.title("🗑️ Delete Equipment")

    if equipment:

        ids = [x[0] for x in equipment]

        selected_id = st.selectbox(
            "Select Equipment ID",
            ids
        )

        confirm = st.checkbox(
            "I confirm that I want to delete this equipment."
        )

        if st.button("Delete Equipment"):

            if confirm:

                equipment = [
                    x for x in equipment
                    if x[0] != selected_id
                ]

                write_records(EQUIPMENT_FILE, equipment)

                statuses.pop(selected_id, None)
                update_status_file()

                st.success("Equipment deleted successfully!")
                st.rerun()

            else:
                st.warning("Please confirm before deleting.")

    else:
        st.info("No equipment available.")


# 5. UPDATE STATUS
elif page == "Update Equipment Status":

    st.title("🔄 Update Equipment Status")

    if equipment:

        ids = [x[0] for x in equipment]

        selected_id = st.selectbox(
            "Select Equipment ID",
            ids
        )

        new_status = st.selectbox(
            "New Status",
            ["Operational", "Under Maintenance", "Fault Reported"]
        )

        if st.button("Update Status"):

            statuses[selected_id] = new_status
            update_status_file()

            st.success("Equipment status updated successfully!")
            st.rerun()

    else:
        st.info("No equipment available.")


# 6. CALIBRATION RECORDS
elif page == "Calibration":

    st.title("📅 Calibration Records")

    if calibrations:

        for record in calibrations:
            st.write(" | ".join(record))

    else:
        st.info("No calibration records available.")


# 7. ADD CALIBRATION
elif page == "Add Calibration":

    st.title("➕ Add Calibration Record")

    ids = [x[0] for x in equipment]

    if ids:

        with st.form("calibration_form"):

            equipment_id = st.selectbox("Equipment ID", ids)

            last_date = st.date_input(
                "Last Calibration Date",
                value=date.today()
            )

            next_date = st.date_input(
                "Next Calibration Date",
                value=date.today() + timedelta(days=180)
            )

            submitted = st.form_submit_button("Save Calibration")

        if submitted:

            if next_date <= last_date:
                st.error("Next calibration date must be after last calibration date.")

            else:

                save_record(
                    CALIBRATION_FILE,
                    [
                        equipment_id,
                        str(last_date),
                        str(next_date)
                    ]
                )

                st.success("Calibration details saved successfully!")
                st.rerun()

    else:
        st.info("Add equipment before adding calibration.")


# 8. FAULT REPORTS
elif page == "Fault Reports":

    st.title("⚠️ Fault Reports")

    if faults:

        for record in faults:
            st.write(" | ".join(record))

    else:
        st.info("No fault reports available.")


# 9. ADD FAULT REPORT
elif page == "Add Fault Report":

    st.title("➕ Report Equipment Fault")

    ids = [x[0] for x in equipment]

    if ids:

        with st.form("fault_form"):

            equipment_id = st.selectbox("Equipment ID", ids)

            description = st.text_area(
                "Describe the equipment fault"
            )

            reported_by = st.text_input("Reported By")

            submitted = st.form_submit_button("Submit Fault Report")

        if submitted:

            if not description.strip() or not reported_by.strip():
                st.error("Please fill in all fields.")

            else:

                save_record(
                    FAULT_FILE,
                    [
                        equipment_id,
                        description.strip(),
                        reported_by.strip()
                    ]
                )

                st.success("Fault report submitted successfully!")
                st.rerun()

    else:
        st.info("Add equipment before reporting a fault.")


# 10. MAINTENANCE RECORDS
elif page == "Maintenance":

    st.title("🔧 Maintenance Records")

    if maintenance:

        for record in maintenance:
            st.write(" | ".join(record))

    else:
        st.info("No maintenance records available.")


# 11. ADD MAINTENANCE
elif page == "Add Maintenance":

    st.title("➕ Add Maintenance Record")

    ids = [x[0] for x in equipment]

    if ids:

        with st.form("maintenance_form"):

            equipment_id = st.selectbox("Equipment ID", ids)

            maintenance_date = st.date_input(
                "Maintenance Date",
                value=date.today()
            )

            details = st.text_area("Maintenance Details")

            submitted = st.form_submit_button("Save Maintenance")

        if submitted:

            if not details.strip():
                st.error("Please enter maintenance details.")

            else:

                save_record(
                    MAINTENANCE_FILE,
                    [
                        equipment_id,
                        str(maintenance_date),
                        details.strip()
                    ]
                )

                st.success("Maintenance details saved successfully!")
                st.rerun()

    else:
        st.info("Add equipment before adding maintenance.")


# 12. MAINTENANCE HISTORY
elif page == "Maintenance History":

    st.title("📚 Equipment Maintenance History")

    ids = [x[0] for x in equipment]

    if ids:

        selected_id = st.selectbox(
            "Select Equipment",
            ids
        )

        history = [
            record for record in maintenance
            if len(record) >= 3 and record[0] == selected_id
        ]

        st.subheader(f"History for {selected_id}")

        if history:

            for record in reversed(history):
                with st.expander(record[1]):
                    st.write(record[2])

        else:
            st.info("No maintenance history for this equipment.")

    else:
        st.info("No equipment available.")


# 13. DOWNLOAD REPORTS
elif page == "Download Reports":

    st.title("📥 Download Reports")

    reports = [
        ("Equipment Report", equipment, "equipment_report.csv"),
        ("Calibration Report", calibrations, "calibration_report.csv"),
        ("Fault Report", faults, "fault_report.csv"),
        ("Maintenance Report", maintenance, "maintenance_report.csv")
    ]

    for title, records, filename in reports:

        st.subheader(title)

        st.download_button(
            label=f"Download {title}",
            data=make_csv(records),
            file_name=filename,
            mime="text/csv"
        )

