// borrow_records.js
// Used only on the Borrow Records page (borrowing/borrow_list.html).
// Loads all borrow records ONCE from the JSON API, searches and filters
// them in JavaScript, and handles "Mark as Returned" without a page reload.


// ===== Helpers =====

// Reads a cookie by name. We need the "csrftoken" cookie because Django
// requires the CSRF token (in the X-CSRFToken header) for every POST.
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== "") {
        const cookies = document.cookie.split(";");
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === name + "=") {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}


// Shows a Bootstrap alert at the top of the page.
// type is a Bootstrap color: "success", "danger", "warning", ...
function showAlert(message, type) {
    const container = document.getElementById("alert-container");
    container.innerHTML = `
        <div class="alert alert-${type} alert-dismissible fade show" role="alert" id="js-alert">
            ${escapeHtml(message)}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        </div>`;
}


// Makes text safe to put inside HTML (so a name like "<b>" is shown as text).
function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}


// Returns the soft pill badge for a display status (same classes as _status_badge.html).
function statusBadge(displayStatus) {
    if (displayStatus === "Overdue") {
        return '<span class="app-pill app-pill-overdue">Overdue</span>';
    }
    if (displayStatus === "Returned") {
        return '<span class="app-pill app-pill-returned">Returned</span>';
    }
    return '<span class="app-pill app-pill-borrowed">Borrowed</span>';
}


// ===== Page logic =====

// All borrow records from the API are kept in this array.
let allBorrows = [];

// Page elements we use.
const searchInput = document.getElementById("borrow-search");
const statusFilter = document.getElementById("borrow-status-filter");
const tableBody = document.getElementById("borrow-table-body");
const countText = document.getElementById("borrow-count");


// Shows one message row in the table (used for loading and error messages).
function showTableMessage(message, cssClass) {
    tableBody.innerHTML =
        `<tr><td colspan="7" class="app-empty ${cssClass}">${message}</td></tr>`;
    countText.textContent = "";
}


// Gets all borrow records from /api/borrows/ and saves them in allBorrows.
async function loadBorrows() {
    showTableMessage("Loading borrow records...", "text-muted");

    try {
        const response = await fetch("/api/borrows/");

        // 401 = the login session has expired.
        if (response.status === 401) {
            showTableMessage(
                'Your session has expired. Please <a href="/accounts/login/">log in again</a>.',
                "text-danger"
            );
            return;
        }
        if (!response.ok) {
            showTableMessage("Could not load borrow records. Please try again.", "text-danger");
            return;
        }

        const data = await response.json();
        allBorrows = data.results;
        renderBorrows();
    } catch (error) {
        // The server could not be reached at all.
        showTableMessage("Network error. Please check your connection and try again.", "text-danger");
    }
}


// Filters allBorrows by the search text and status,
// then rebuilds the table rows and the "Showing X of Y" text.
function renderBorrows() {
    const searchText = searchInput.value.trim().toLowerCase();
    const status = statusFilter.value;

    // Keep only the records that match both filters.
    // We filter on display_status, so "Borrowed" means borrowed and NOT overdue.
    const filtered = allBorrows.filter(function (record) {
        const matchesSearch =
            record.student_name.toLowerCase().includes(searchText) ||
            record.equipment_name.toLowerCase().includes(searchText);
        const matchesStatus = status === "" || record.display_status === status;
        return matchesSearch && matchesStatus;
    });

    if (filtered.length === 0) {
        showTableMessage("No borrow records found.", "text-muted");
    } else {
        let rows = "";
        filtered.forEach(function (record) {
            // The Return button is shown only for items that are still borrowed.
            let returnButton = "";
            if (record.status === "Borrowed") {
                returnButton = `
                    <button type="button" class="btn app-act app-act-return" id="btn-return-${record.id}"
                            onclick="markAsReturned(${record.id})">
                        <i class="bi bi-box-arrow-in-left"></i> Return
                    </button>`;
            }

            rows += `
                <tr>
                    <td class="fw-semibold">${escapeHtml(record.student_name)}</td>
                    <td>${escapeHtml(record.equipment_name)}</td>
                    <td class="app-num">${record.date_borrowed}</td>
                    <td class="app-num">${record.due_date}</td>
                    <td class="app-num">${record.date_returned || "—"}</td>
                    <td>${statusBadge(record.display_status)}</td>
                    <td class="text-end text-nowrap">
                        ${returnButton}
                        <a href="/borrows/${record.id}/edit/" class="btn app-act" id="btn-edit-${record.id}">
                            <i class="bi bi-pencil"></i> Edit
                        </a>
                        <a href="/borrows/${record.id}/delete/" class="btn app-act app-act-delete" id="btn-delete-${record.id}">
                            <i class="bi bi-trash"></i> Delete
                        </a>
                    </td>
                </tr>`;
        });
        tableBody.innerHTML = rows;
    }

    countText.textContent = `Showing ${filtered.length} of ${allBorrows.length} records`;
}


// Sends POST /api/borrows/<id>/return/ to mark a record as returned.
// On success, updates that record in allBorrows and re-draws the table
// (no page reload), then shows a success alert.
async function markAsReturned(id) {
    const button = document.getElementById(`btn-return-${id}`);
    button.disabled = true;
    button.textContent = "Returning...";

    try {
        const response = await fetch(`/api/borrows/${id}/return/`, {
            method: "POST",
            headers: {
                "X-CSRFToken": getCookie("csrftoken"),
            },
        });
        const data = await response.json();

        if (response.ok) {
            // Replace the old record in the array with the updated one from the API.
            const index = allBorrows.findIndex(function (record) {
                return record.id === id;
            });
            allBorrows[index] = data;
            renderBorrows();
            showAlert(data.message, "success");
        } else {
            // 400 (already returned), 401, 404, ... : show the API's error message.
            showAlert(data.error || "Could not mark the item as returned.", "danger");
            renderBorrows();
        }
    } catch (error) {
        showAlert("Network error. Please try again.", "danger");
        renderBorrows();
    }
}


// Resets the search box and dropdown, then shows the full list again.
function clearFilters() {
    searchInput.value = "";
    statusFilter.value = "";
    renderBorrows();
}


// Re-run the filter every time the user types or changes the dropdown.
searchInput.addEventListener("input", renderBorrows);
statusFilter.addEventListener("change", renderBorrows);
document.getElementById("btn-clear-filters").addEventListener("click", clearFilters);
document.getElementById("btn-refresh").addEventListener("click", loadBorrows);

// Load the borrow records as soon as the page opens.
loadBorrows();
