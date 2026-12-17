Chart.register(ChartDataLabels);


// ==========================================
// FILTER PARAMETERS
// ==========================================

function getFilterParams() {
    const params = new URLSearchParams();

    const department =
        document.getElementById("department").value;

    const gender =
        document.getElementById("gender").value;

    const ageGroup =
        document.getElementById("ageGroup").value;

    const visitDate =
        document.getElementById("visitDate").value;

    if (department) {
        params.set("department", department);
    }

    if (gender) {
        params.set("gender", gender);
    }

    if (ageGroup) {
        params.set("age_group", ageGroup);
    }

    if (visitDate) {
        params.set("visit_date", visitDate);
    }

    return params.toString();
}


// ==========================================
// COMMON API FUNCTION
// ==========================================

async function fetchData(endpoint, params = "") {

    const url = params
        ? endpoint + "?" + params
        : endpoint;

    const response = await fetch(url);

    if (!response.ok) {
        throw new Error("Failed to load " + endpoint);
    }

    return await response.json();
}


// ==========================================
// DEPARTMENT DROPDOWN
// ==========================================

async function loadFilterOptions() {

    const data = await fetchData("/api/filter-options");

    const dropdown =
        document.getElementById("department");

    dropdown.innerHTML =
        '<option value="">All Departments</option>';

    data.forEach(item => {

        const option = document.createElement("option");

        option.value = item.department;
        option.textContent = item.department;

        dropdown.appendChild(option);
    });
}


// ==========================================
// SUMMARY CARDS
// ==========================================

function updateSummary(data) {

    document.getElementById("total-visits").textContent =
        data.total_visits.toLocaleString();

    document.getElementById("avg-wait-time").textContent =
        data.avg_wait_time !== null
            ? data.avg_wait_time + " min"
            : "N/A";

    document.getElementById("avg-satisfaction").textContent =
        data.avg_satisfaction !== null
            ? data.avg_satisfaction + " / 10"
            : "N/A";

    const admissionRate = data.total_visits
        ? data.total_admissions / data.total_visits * 100
        : null;

    document.getElementById("admission-rate").textContent =
        admissionRate !== null
            ? admissionRate.toFixed(2) + "%"
            : "N/A";
}


// ==========================================
// COMMON CHART CREATION
// ==========================================

function createChart(canvasId, config) {

    const canvas = document.getElementById(canvasId);

    if (!canvas) {
        throw new Error("Missing canvas: " + canvasId);
    }

    const existingChart = Chart.getChart(canvas);

    if (existingChart) {
        existingChart.destroy();
    }

    return new Chart(canvas, config);
}


// ==========================================
// COMMON BAR CHART
// ==========================================

function createBarChart(
    canvasId,
    labels,
    values,
    color,
    horizontal = false,
    waitingTime = false
) {

    createChart(canvasId, {

        type: "bar",

        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: color,
                borderRadius: 5
            }]
        },

        options: {

            responsive: true,

            indexAxis: horizontal ? "y" : "x",

            plugins: {

                legend: {
                    display: false
                },

                datalabels: {

                    anchor: "end",
                    align: "end",
                    color: "#163957",

                    font: {
                        weight: "bold",
                        size: 11
                    },

                    formatter: value => {

                        if (value === null) {
                            return "";
                        }

                        return waitingTime
                            ? value.toFixed(2) + " min"
                            : value.toLocaleString();
                    }
                }
            },

            layout: {
                padding: {
                    right: horizontal ? 65 : 10,
                    top: 15
                }
            },

            scales: {

                x: horizontal
                    ? {
                        beginAtZero: true,
                        grace: "15%"
                    }
                    : {
                        ticks: {
                            autoSkip: false
                        }
                    },

                y: horizontal
                    ? {
                        ticks: {
                            autoSkip: false
                        }
                    }
                    : {
                        beginAtZero: true,
                        grace: "15%"
                    }
            }
        }
    });
}


// ==========================================
// COMMON DOUGHNUT CHART
// ==========================================

function createDoughnutChart(
    canvasId,
    labels,
    values,
    colors
) {

    createChart(canvasId, {

        type: "doughnut",

        data: {

            labels: labels,

            datasets: [{
                data: values,
                backgroundColor: colors,
                borderWidth: 2
            }]
        },

        options: {

            responsive: true,
            cutout: "65%",

            plugins: {

                legend: {
                    position: "bottom"
                },

                datalabels: {

                    color: "#ffffff",
                    textAlign: "center",

                    font: {
                        weight: "bold",
                        size: 13
                    },

                    formatter: (value, context) => {

                        const total =
                            context.dataset.data.reduce(
                                (a, b) => a + b, 0
                            );

                        if (!total || !value) {
                            return "";
                        }

                        const percentage =
                            (value / total * 100).toFixed(2);

                        return value.toLocaleString()
                            + "\n"
                            + percentage
                            + "%";
                    }
                }
            }
        }
    });
}


// ==========================================
// LOAD COMPLETE DASHBOARD
// ==========================================

let latestRequest = 0;

async function loadDashboard() {

    const requestId = ++latestRequest;

    try {

        const params = getFilterParams();

        const [
            summary,
            departments,
            gender,
            ageGroups,
            admissions,
            waitingTime,
            satisfaction
        ] = await Promise.all([

            fetchData("/api/summary", params),

            fetchData("/api/departments", params),

            fetchData("/api/gender", params),

            fetchData("/api/age-groups", params),

            fetchData("/api/admission-status", params),

            fetchData("/api/waiting-time", params),

            fetchData("/api/satisfaction", params)

        ]);

        if (requestId !== latestRequest) {
            return;
        }


        // SUMMARY CARDS

        updateSummary(summary);


        // CHART 1: DEPARTMENT DISTRIBUTION

        createBarChart(
            "departmentChart",
            departments.map(item => item.department),
            departments.map(item => item.total_visits),
            "#2563eb",
            true
        );


        // CHART 2: GENDER DISTRIBUTION

        createDoughnutChart(
            "genderChart",
            gender.map(item => item.gender),
            gender.map(item => item.total_visits),
            gender.map(item =>
                item.gender === "Male"
                    ? "#2563eb"
                    : item.gender === "Female"
                        ? "#ec4899"
                        : "#94a3b8"
            )
        );


        // CHART 3: AGE GROUP DISTRIBUTION

        createBarChart(
            "ageGroupChart",
            ageGroups.map(item => item.age_group),
            ageGroups.map(item => item.total_visits),
            "#0d9488"
        );


        // CHART 4: ADMISSION STATUS

        createDoughnutChart(
            "admissionChart",
            admissions.map(item => item.admission_status),
            admissions.map(item => item.total_visits),
            admissions.map(item =>
                item.admission_status === "Admitted"
                    ? "#2563eb"
                    : item.admission_status === "Not Admitted"
                        ? "#f59e0b"
                        : "#94a3b8"
            )
        );


        // CHART 5: AVERAGE WAITING TIME

        createBarChart(
            "waitingTimeChart",
            waitingTime.map(item => item.department),
            waitingTime.map(item =>
                item.avg_wait_time === null
                    ? null
                    : Number(item.avg_wait_time)
            ),
            "#8b5cf6",
            true,
            true
        );


        // CHART 6: SATISFACTION DISTRIBUTION

        createBarChart(
            "satisfactionChart",
            satisfaction.map(item =>
                Number(item.satisfaction_score)
            ),
            satisfaction.map(item => item.total_visits),
            "#16a34a"
        );

    } catch (error) {

        if (requestId === latestRequest) {
            console.error("Dashboard error:", error);
        }
    }
}


// ==========================================
// RESET FILTERS
// ==========================================

function resetFilters() {

    document.getElementById("department").value = "";

    document.getElementById("gender").value = "";

    document.getElementById("ageGroup").value = "";

    document.getElementById("visitDate").value = "";

    loadDashboard();
}


// ==========================================
// INITIALIZE DASHBOARD
// ==========================================

document.addEventListener(
    "DOMContentLoaded",
    async function () {

        try {
            await loadFilterOptions();
        } catch (error) {
            console.error("Filter options error:", error);
        }

        const filterIds = [
            "department",
            "gender",
            "ageGroup",
            "visitDate"
        ];

        filterIds.forEach(id => {

            document.getElementById(id)
                .addEventListener(
                    "change",
                    loadDashboard
                );
        });

        const resetButton =
            document.getElementById("resetFilters");

        if (resetButton) {

            resetButton.addEventListener(
                "click",
                resetFilters
            );
        }

        await loadDashboard();
    }
);