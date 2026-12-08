// equipment_search.js
// Used only on the Equipment page (equipment/equipment_list.html).
// Loads all equipment ONCE from the JSON API, then searches and filters
// the list in JavaScript (no page reload, no extra requests while typing).

// All equipment from the API is kept in this array.
let allEquipment = [];

// Page elements we use.
const searchInput = document.getElementById("equipment-search");
const categoryFilter = document.getElementById("category-filter");
const statusFilter = document.getElementById("status-filter");
const tableBody = document.getElementById("equipment-table-body");
const countText = document.getElementById("equipment-count");

// The 4 laboratory categories: short name, Bootstrap Icon and pill colour class.
// (Keys are the values saved in the database; same as partials/_category_pill.html.)
const CATEGORY_INFO = {
    "Glassware": { label: "Glassware", icon: "bi-cup", cls: "app-cat-glass" },
    "Measuring tools": { label: "Measuring Tools", icon: "bi-rulers", cls: "app-cat-measure" },
    "Heating equipment": { label: "Heating Equipment", icon: "bi-fire", cls: "app-cat-heat" },
    "Holding and support tools": { label: "Holding & Support Tools", icon: "bi-tools", cls: "app-cat-hold" },
};


// Makes text safe to put inside HTML (so a name like "<b>" is shown as text).
function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}


// Returns the soft pill badge for a status (same classes as _status_badge.html).
function statusBadge(status) {
    if (status === "Available") {
        return '<span class="app-pill app-pill-available">Available</span>';
    }
    return '<span class="app-pill app-pill-borrowed">Borrowed</span>';
}


// Returns the tinted category pill with its icon.
function categoryPill(category) {
    const info = CATEGORY_INFO[category];
    if (!info) {
        return `<span class="app-cat app-cat-hold">${escapeHtml(category)}</span>`;
    }
    return `<span class="app-cat ${info.cls}"><i class="bi ${info.icon}" aria-hidden="true"></i>${escapeHtml(info.label)}</span>`;
}


// Shows one message row in the table (used for loading and error messages).
function showTableMessage(message, cssClass) {
    tableBody.innerHTML =
        `<tr><td colspan="5" class="app-empty ${cssClass}">${message}</td></tr>`;
    countText.textContent = "";
}


// Gets all equipment from /api/equipment/ and saves it in allEquipment.
async function loadEquipment() {
    showTableMessage("Loading equipment...", "text-muted");

    try {
        const response = await fetch("/api/equipment/");

        // 401 = the login session has expired.
        if (response.status === 401) {
            showTableMessage(
                'Your session has expired. Please <a href="/accounts/login/">log in again</a>.',
                "text-danger"
            );
            return;
        }
        if (!response.ok) {
            showTableMessage("Could not load equipment. Please try again.", "text-danger");
            return;
        }

        const data = await response.json();
        allEquipment = data.results;
        renderEquipment();
    } catch (error) {
        // The server could not be reached at all.
        showTableMessage("Network error. Please check your connection and try again.", "text-danger");
    }
}


// Filters allEquipment by the search text, category, and status,
// then rebuilds the table rows and the "Showing X of Y" text.
function renderEquipment() {
    const searchText = searchInput.value.trim().toLowerCase();
    const category = categoryFilter.value;
    const status = statusFilter.value;

    // Keep only the items that match every filter.
    const filtered = allEquipment.filter(function (item) {
        const matchesSearch =
            item.name.toLowerCase().includes(searchText) ||
            item.serial_number.toLowerCase().includes(searchText);
        const matchesCategory = category === "" || item.category === category;
        const matchesStatus = status === "" || item.status === status;
        return matchesSearch && matchesCategory && matchesStatus;
    });

    if (filtered.length === 0) {
        showTableMessage("No equipment found.", "text-muted");
    } else {
        let rows = "";
        filtered.forEach(function (item) {
            rows += `
                <tr>
                    <td class="fw-semibold">${escapeHtml(item.name)}</td>
                    <td>${escapeHtml(item.serial_number)}</td>
                    <td>${categoryPill(item.category)}</td>
                    <td>${statusBadge(item.status)}</td>
                    <td class="text-end text-nowrap">
                        <a href="/equipment/${item.id}/edit/" class="btn app-act" id="btn-edit-${item.id}">
                            <i class="bi bi-pencil"></i> Edit
                        </a>
                        <a href="/equipment/${item.id}/delete/" class="btn app-act app-act-delete" id="btn-delete-${item.id}">
                            <i class="bi bi-trash"></i> Delete
                        </a>
                    </td>
                </tr>`;
        });
        tableBody.innerHTML = rows;
    }

    countText.textContent = `Showing ${filtered.length} of ${allEquipment.length} equipment`;
}


// Resets the search box and dropdowns, then shows the full list again.
function clearFilters() {
    searchInput.value = "";
    categoryFilter.value = "";
    statusFilter.value = "";
    renderEquipment();
}


// Re-run the filter every time the user types or changes a dropdown.
searchInput.addEventListener("input", renderEquipment);
categoryFilter.addEventListener("change", renderEquipment);
statusFilter.addEventListener("change", renderEquipment);
document.getElementById("btn-clear-filters").addEventListener("click", clearFilters);
document.getElementById("btn-refresh").addEventListener("click", loadEquipment);

// Load the equipment as soon as the page opens.
loadEquipment();
