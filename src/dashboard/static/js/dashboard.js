// AI Smart Airport Dashboard JavaScript

// Global variables
let currentDashboardId = null;
let dashboardData = null;
let airportsData = null;
let widgetRefreshTimers = {};

// DOM Elements
let airportGridEl;
let dashboardSectionEl;
let dashboardNameEl;
let dashboardDescriptionEl;
let widgetsContainerEl;
let refreshBtnEl;
let backToAirportsBtnEl;
let fullscreenBtnEl;

// Templates
let chartWidgetTemplate;
let tableWidgetTemplate;
let metricWidgetTemplate;
let baggageTrackingTemplate;

// Initialize dashboard
document.addEventListener('DOMContentLoaded', () => {
    console.log('Initializing AI Smart Airport Dashboard...');
    
    // Initialize DOM elements
    airportGridEl = document.getElementById('airport-grid');
    dashboardSectionEl = document.getElementById('dashboard-section');
    dashboardNameEl = document.getElementById('dashboard-name');
    dashboardDescriptionEl = document.getElementById('dashboard-description');
    widgetsContainerEl = document.getElementById('widgets-container');
    refreshBtnEl = document.getElementById('refresh-btn');
    backToAirportsBtnEl = document.getElementById('back-to-airports');
    fullscreenBtnEl = document.getElementById('fullscreen-btn');
    
    // Initialize templates
    chartWidgetTemplate = document.getElementById('chart-widget-template');
    tableWidgetTemplate = document.getElementById('table-widget-template');
    metricWidgetTemplate = document.getElementById('metric-widget-template');
    baggageTrackingTemplate = document.getElementById('baggage-tracking-template');
    
    // Initialize theme
    initTheme();
    
    // Load airports list
    loadAirports();
    
    // Event listeners
    if (backToAirportsBtnEl) {
        backToAirportsBtnEl.addEventListener('click', showAirportSelection);
    }
    
    if (refreshBtnEl) {
        refreshBtnEl.addEventListener('click', refreshDashboard);
    }
    
    if (fullscreenBtnEl) {
        fullscreenBtnEl.addEventListener('click', toggleFullscreen);
    }
    
    // Theme toggle
    const themeToggleBtn = document.getElementById('theme-toggle');
    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', toggleTheme);
    }
    
    // Fullscreen modal events
    const fullscreenModal = document.getElementById('fullscreen-modal');
    if (fullscreenModal) {
        const closeModalBtn = fullscreenModal.querySelector('.close-modal');
        if (closeModalBtn) {
            closeModalBtn.addEventListener('click', closeFullscreenModal);
        }
        
        // Close modal when clicking outside
        fullscreenModal.addEventListener('click', (event) => {
            if (event.target === fullscreenModal) {
                closeFullscreenModal();
            }
        });
    }
});

// Load airports list
async function loadAirports() {
    try {
        console.log('Loading airports...');
        
        // Get dashboards (which represent airports)
        const response = await fetch('/api/dashboards');
        const dashboards = await response.json();
        
        if (dashboards && dashboards.length > 0) {
            airportsData = dashboards;
            renderAirportGrid(dashboards);
        } else {
            showError('No airports found');
        }
    } catch (error) {
        console.error('Error loading airports:', error);
        showError('Failed to load airports');
    }
}

// Render airport grid
function renderAirportGrid(airports) {
    if (!airportGridEl) return;
    
    airportGridEl.innerHTML = '';
    
    airports.forEach(airport => {
        const airportCard = createAirportCard(airport);
        airportGridEl.appendChild(airportCard);
    });
}

// Create airport card
function createAirportCard(airport) {
    const card = document.createElement('div');
    card.className = 'airport-card';
    card.addEventListener('click', () => loadDashboard(airport.id));
    
    // Extract airport code from name (e.g., "DEL - Indira Gandhi International Airport")
    const airportCode = airport.name.split(' - ')[0];
    const airportName = airport.name.split(' - ')[1] || airport.name;
    
    card.innerHTML = `
        <div class="airport-code">${airportCode}</div>
        <h3>${airportName}</h3>
        <div class="airport-details">${airport.description || 'Airport Dashboard'}</div>
        <div class="airport-stats">
            <div class="airport-stat">
                <div class="stat-value">${airport.widgets ? airport.widgets.length : 0}</div>
                <div class="stat-label">Widgets</div>
            </div>
            <div class="airport-stat">
                <div class="stat-value">${airport.last_accessed ? 'Active' : 'New'}</div>
                <div class="stat-label">Status</div>
            </div>
        </div>
        <button class="view-dashboard">View Dashboard</button>
    `;
    
    return card;
}

// Load dashboard
async function loadDashboard(dashboardId) {
    try {
        console.log('Loading dashboard:', dashboardId);
        
        // Get dashboard data
        const response = await fetch(`/api/dashboards/${dashboardId}`);
        const dashboard = await response.json();
        
        if (dashboard) {
            currentDashboardId = dashboardId;
            dashboardData = dashboard;
            
            // Show dashboard section
            showDashboard();
            
            // Load dashboard content
            loadDashboardContent(dashboard);
        } else {
            showError('Dashboard not found');
        }
    } catch (error) {
        console.error('Error loading dashboard:', error);
        showError('Failed to load dashboard');
    }
}

// Show dashboard section
function showDashboard() {
    if (airportGridEl) airportGridEl.parentElement.style.display = 'none';
    if (dashboardSectionEl) dashboardSectionEl.style.display = 'block';
}

// Show airport selection
function showAirportSelection() {
    if (airportGridEl) airportGridEl.parentElement.style.display = 'block';
    if (dashboardSectionEl) dashboardSectionEl.style.display = 'none';
    currentDashboardId = null;
    dashboardData = null;
}

// Load dashboard content
function loadDashboardContent(dashboard) {
    if (!dashboardNameEl || !dashboardDescriptionEl || !widgetsContainerEl) return;
    
    console.log('Loading dashboard content:', dashboard);
    
    // Update dashboard header
    dashboardNameEl.textContent = dashboard.name;
    dashboardDescriptionEl.textContent = dashboard.description || '';
    
    // Load widgets
    loadWidgets(dashboard);
}

// Load widgets
async function loadWidgets(dashboard) {
    if (!widgetsContainerEl) return;
    
    console.log('Loading widgets for dashboard:', dashboard);
    console.log('Dashboard widgets:', dashboard.widgets);
    
    widgetsContainerEl.innerHTML = '';
    
    if (!dashboard.widgets || dashboard.widgets.length === 0) {
        console.log('No widgets found in dashboard');
        widgetsContainerEl.innerHTML = '<div class="loading-container"><p>No widgets found</p></div>';
        return;
    }
    
    // Sort widgets by position
    const sortedWidgets = Object.values(dashboard.widgets).sort((a, b) => {
        if (a.position && b.position) {
            if (a.position.y !== b.position.y) return a.position.y - b.position.y;
            return a.position.x - b.position.x;
        }
        return 0;
    });
    
    console.log('Sorted widgets:', sortedWidgets);
    
    for (const widget of sortedWidgets) {
        try {
            console.log('Creating widget:', widget);
            const widgetElement = await createWidget(widget);
            if (widgetElement) {
                widgetsContainerEl.appendChild(widgetElement);
                console.log('Widget added to dashboard:', widget.title);
            }
        } catch (error) {
            console.error('Error creating widget:', error);
        }
    }
}

// Create widget
async function createWidget(widget) {
    try {
        let widgetElement;
        
        switch (widget.type) {
            case 'chart':
                widgetElement = createChartWidget(widget);
                break;
            case 'table':
                widgetElement = createTableWidget(widget);
                break;
            case 'metric':
                widgetElement = createMetricWidget(widget);
                break;
            default:
                console.warn('Unknown widget type:', widget.type);
                return null;
        }
        
        if (widgetElement) {
            // Add event listeners
            addWidgetEventListeners(widgetElement, widget);
            
            // Load widget data
            await loadWidgetData(widgetElement, widget);
        }
        
        return widgetElement;
    } catch (error) {
        console.error('Error creating widget:', error);
        return null;
    }
}

// Create chart widget
function createChartWidget(widget) {
    const template = chartWidgetTemplate.cloneNode(true);
    template.removeAttribute('id');
    template.style.display = 'block';
    
    const titleEl = template.querySelector('.widget-title');
    if (titleEl) titleEl.textContent = widget.title;
    
    // Add widget type class for specific styling
    template.classList.add(`widget-${widget.chart_type || 'default'}`);
    
    return template;
}

// Create table widget
function createTableWidget(widget) {
    const template = tableWidgetTemplate.cloneNode(true);
    template.removeAttribute('id');
    template.style.display = 'block';
    
    const titleEl = template.querySelector('.widget-title');
    if (titleEl) titleEl.textContent = widget.title;
    
    // Add widget type class for specific styling
    template.classList.add(`widget-table-${widget.data_source || 'default'}`);
    
    return template;
}

// Create metric widget
function createMetricWidget(widget) {
    const template = metricWidgetTemplate.cloneNode(true);
    template.removeAttribute('id');
    template.style.display = 'block';
    
    const titleEl = template.querySelector('.widget-title');
    if (titleEl) titleEl.textContent = widget.title;
    
    // Add widget type class for specific styling
    template.classList.add(`widget-metric-${widget.data_source || 'default'}`);
    
    return template;
}

// Add widget event listeners
function addWidgetEventListeners(widgetElement, widget) {
    // Refresh button
    const refreshBtn = widgetElement.querySelector('.widget-refresh-btn');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', () => refreshWidget(widgetElement, widget));
    }
    
    // Fullscreen button
    const fullscreenBtn = widgetElement.querySelector('.widget-fullscreen-btn');
    if (fullscreenBtn) {
        fullscreenBtn.addEventListener('click', () => openWidgetFullscreen(widgetElement, widget));
    }
}

// Load widget data
async function loadWidgetData(widgetElement, widget) {
    try {
        const dataSource = widget.data_source || 'passenger_flow';
        console.log(`Loading data for widget ${widget.title} from source: ${dataSource}`);
        
        const response = await fetch(`/api/data_sources/${dataSource}`);
        const data = await response.json();
        
        console.log(`Data received for ${dataSource}:`, data);
        
        if (data && !data.error) {
            renderWidgetData(widgetElement, widget, data);
        } else {
            showWidgetError(widgetElement, data.error || 'Failed to load data');
        }
    } catch (error) {
        console.error('Error loading widget data:', error);
        showWidgetError(widgetElement, 'Failed to load data');
    }
}

// Render widget data
function renderWidgetData(widgetElement, widget, data) {
    try {
        switch (widget.type) {
            case 'chart':
                renderChartData(widgetElement, widget, data);
                break;
            case 'table':
                renderTableData(widgetElement, widget, data);
                break;
            case 'metric':
                renderMetricData(widgetElement, widget, data);
                break;
        }
    } catch (error) {
        console.error('Error rendering widget data:', error);
        showWidgetError(widgetElement, 'Failed to render data');
    }
}

// Render chart data
function renderChartData(widgetElement, widget, data) {
    const chartContainer = widgetElement.querySelector('.chart-container');
    if (!chartContainer) return;
    
    console.log(`Rendering chart for widget: ${widget.title}`, data);
    
    // Use Plotly.js for charts
    if (typeof Plotly !== 'undefined') {
        let chartData = [];
        let layout = {
            title: widget.title,
            margin: { t: 40, r: 20, b: 40, l: 60 },
            height: 280
        };
        
        switch (widget.chart_type) {
            case 'line':
                if (data.passenger_flow) {
                    chartData = [{
                        x: data.passenger_flow.map(d => d.time),
                        y: data.passenger_flow.map(d => d.count),
                        type: 'scatter',
                        mode: 'lines+markers',
                        name: 'Passenger Flow'
                    }];
                } else {
                    // Generate sample data if no real data
                    const hours = Array.from({length: 24}, (_, i) => `${i}:00`);
                    const counts = hours.map(() => Math.floor(Math.random() * 100) + 50);
                    chartData = [{
                        x: hours,
                        y: counts,
                        type: 'scatter',
                        mode: 'lines+markers',
                        name: 'Passenger Flow'
                    }];
                }
                break;
            case 'bar':
                if (data.queue_length) {
                    chartData = [{
                        x: data.queue_length.map(d => d.checkpoint),
                        y: data.queue_length.map(d => d.length),
                        type: 'bar',
                        name: 'Queue Length'
                    }];
                } else {
                    // Generate sample data
                    const checkpoints = ['Security A', 'Security B', 'Check-in', 'Immigration'];
                    const lengths = checkpoints.map(() => Math.floor(Math.random() * 20) + 5);
                    chartData = [{
                        x: checkpoints,
                        y: lengths,
                        type: 'bar',
                        name: 'Queue Length'
                    }];
                }
                break;
            case 'pie':
                if (data && data.resources) {
                    const resources = Object.keys(data.resources);
                    const values = resources.map(r => data.resources[r].utilization);
                    chartData = [{
                        labels: resources,
                        values: values,
                        type: 'pie',
                        name: 'Resource Utilization'
                    }];
                } else {
                    // Generate sample data
                    chartData = [{
                        labels: ['Check-in', 'Security', 'Baggage', 'Parking'],
                        values: [75, 60, 85, 45],
                        type: 'pie',
                        name: 'Resource Utilization'
                    }];
                }
                break;
            case 'custom':
                // Handle custom chart types (like baggage tracking)
                if (data.conveyor_belts) {
                    // Create a custom visualization for conveyor belts
                    chartContainer.innerHTML = createBaggageTrackingHTML(data);
                } else {
                    chartContainer.innerHTML = '<p>Custom chart data not available</p>';
                }
                return; // Don't use Plotly for custom charts
        }
        
        if (chartData.length > 0) {
            console.log('Creating chart with data:', chartData);
            Plotly.newPlot(chartContainer, chartData, layout);
        } else {
            chartContainer.innerHTML = '<p>No chart data available</p>';
        }
    } else {
        chartContainer.innerHTML = '<p>Chart library not loaded</p>';
    }
}

// Create baggage tracking HTML for custom chart type
function createBaggageTrackingHTML(data) {
    if (!data.conveyor_belts) {
        return '<p>No baggage tracking data available</p>';
    }
    
    let html = '<div class="baggage-tracking-widget">';
    html += '<div class="conveyor-belts-container">';
    
    Object.entries(data.conveyor_belts).forEach(([key, belt]) => {
        const isOperational = String(belt.status || '').toLowerCase() === 'operational';
        const statusClass = isOperational ? 'operational' : 'maintenance';
        const utilizationPercent = Math.round((belt.baggage_count / belt.capacity) * 100);
        
        html += `
            <div class="belt-status">
                <div class="belt-header">
                    <h4>${belt.id}</h4>
                    <span class="status-badge ${statusClass}">${belt.status}</span>
                </div>
                <div class="belt-info">
                    <p><strong>Location:</strong> ${belt.location}</p>
                    <p><strong>Baggage:</strong> ${belt.baggage_count}/${belt.capacity}</p>
                    <div class="utilization-bar">
                        <div class="utilization-fill" style="width: ${utilizationPercent}%"></div>
                    </div>
                    <p class="utilization-text">${utilizationPercent}% Full</p>
                </div>
            </div>
        `;
    });
    
    html += '</div></div>';
    return html;
}

// Render table data
function renderTableData(widgetElement, widget, data) {
    const tableContainer = widgetElement.querySelector('.table-container table');
    if (!tableContainer) return;
    
    console.log(`Rendering table for widget: ${widget.title}`, data);
    
    let tableData = [];
    
    switch (widget.data_source) {
        case 'flight_status':
            if (data.flights) {
                tableData = data.flights;
            } else {
                // Generate sample flight data
                tableData = [
                    { 'Flight Number': 'AI-101', 'Origin': 'DEL', 'Destination': 'BLR', 'Status': 'Boarding', 'Departure': '10:30', 'Gate': 'A12' },
                    { 'Flight Number': '6E-205', 'Origin': 'BLR', 'Destination': 'GOX', 'Status': 'Delayed', 'Departure': '11:15', 'Gate': 'B08' },
                    { 'Flight Number': 'SG-301', 'Origin': 'GOX', 'Destination': 'DEL', 'Status': 'On Time', 'Departure': '12:00', 'Gate': 'C15' }
                ];
            }
            break;
        case 'baggage_tracking':
            if (data.conveyor_belts) {
                tableData = Object.entries(data.conveyor_belts).map(([key, belt]) => ({
                    'Belt ID': belt.id,
                    'Status': belt.status,
                    'Location': belt.location,
                    'Baggage Count': belt.baggage_count,
                    'Capacity': belt.capacity
                }));
            } else {
                // Generate sample baggage data
                tableData = [
                    { 'Belt ID': 'CI-01', 'Status': 'Operational', 'Location': 'Check-in', 'Baggage Count': 45, 'Capacity': 100 },
                    { 'Belt ID': 'SEC-01', 'Status': 'Operational', 'Location': 'Security', 'Baggage Count': 23, 'Capacity': 50 },
                    { 'Belt ID': 'SORT-01', 'Status': 'Operational', 'Location': 'Sorting', 'Baggage Count': 67, 'Capacity': 200 }
                ];
            }
            break;
        default:
            tableData = data;
    }
    
    if (tableData.length > 0) {
        const thead = tableContainer.querySelector('thead');
        const tbody = tableContainer.querySelector('tbody');
        
        // Create headers
        const headers = Object.keys(tableData[0]);
        thead.innerHTML = `<tr>${headers.map(h => `<th>${h}</th>`).join('')}</tr>`;
        
        // Create rows
        tbody.innerHTML = tableData.map(row => 
            `<tr>${headers.map(h => `<td>${row[h]}</td>`).join('')}</tr>`
        ).join('');
        
        console.log('Table rendered with data:', tableData);
    } else {
        tableContainer.innerHTML = '<p>No table data available</p>';
    }
}

// Render metric data
function renderMetricData(widgetElement, widget, data) {
    const metricContainer = widgetElement.querySelector('.metric-container');
    if (!metricContainer) return;
    
    console.log(`Rendering metric for widget: ${widget.title}`, data);
    
    let value = 'N/A';
    let label = widget.title;
    
    switch (widget.data_source) {
        case 'airport_info':
            if (data.total_airports) {
                value = data.total_airports;
                label = 'Total Airports';
            } else {
                value = '6';
                label = 'Total Airports';
            }
            break;
        case 'security_status':
            if (data.operational) {
                value = data.operational;
                label = 'Operational Checkpoints';
            } else {
                value = '3';
                label = 'Operational Checkpoints';
            }
            break;
        case 'staff_availability':
            if (data.availability_percentage) {
                value = `${data.availability_percentage.toFixed(1)}%`;
                label = 'Staff Availability';
            } else {
                value = '85.2%';
                label = 'Staff Availability';
            }
            break;
        case 'baggage_tracking':
            if (data.total_baggage) {
                value = data.total_baggage;
                label = 'Total Baggage';
            } else {
                value = '169';
                label = 'Total Baggage';
            }
            break;
        default:
            // Generate sample metric data
            value = Math.floor(Math.random() * 100) + 50;
            label = widget.title;
    }
    
    const valueEl = metricContainer.querySelector('.metric-value');
    const labelEl = metricContainer.querySelector('.metric-label');
    
    if (valueEl) valueEl.textContent = value;
    if (labelEl) labelEl.textContent = label;
    
    console.log(`Metric rendered: ${value} - ${label}`);
}

// Show widget error
function showWidgetError(widgetElement, message) {
    const content = widgetElement.querySelector('.widget-content');
    if (content) {
        content.innerHTML = `
            <div class="error-message">
                <div class="error-icon">
                    <i class="fas fa-exclamation-triangle"></i>
                </div>
                <div class="error-text">
                    <h4>Data Loading Error</h4>
                    <p>${message}</p>
                    <button class="retry-btn" onclick="retryWidgetData(this)">
                        <i class="fas fa-redo"></i> Retry
                    </button>
                </div>
            </div>
        `;
    }
}

// Show widget loading state
function showWidgetLoading(widgetElement) {
    const content = widgetElement.querySelector('.widget-content');
    if (content) {
        content.innerHTML = `
            <div class="loading-state">
                <div class="loading-spinner">
                    <i class="fas fa-spinner fa-spin"></i>
                </div>
                <p>Loading data...</p>
            </div>
        `;
    }
}

// Retry widget data loading
function retryWidgetData(button) {
    const widgetElement = button.closest('.widget');
    const widgetTitle = widgetElement.querySelector('.widget-title').textContent;
    
    // Find the widget data from the current dashboard
    if (dashboardData && dashboardData.widgets) {
        const widget = Object.values(dashboardData.widgets).find(w => w.title === widgetTitle);
        if (widget) {
            showWidgetLoading(widgetElement);
            loadWidgetData(widgetElement, widget);
        }
    }
}

// Refresh widget
async function refreshWidget(widgetElement, widget) {
    await loadWidgetData(widgetElement, widget);
}

// Refresh dashboard
async function refreshDashboard() {
    if (currentDashboardId && dashboardData) {
        await loadDashboardContent(dashboardData);
    }
}

// Open widget fullscreen
function openWidgetFullscreen(widgetElement, widget) {
    const modal = document.getElementById('fullscreen-modal');
    const modalTitle = document.getElementById('modal-title');
    const modalBody = document.getElementById('modal-body');
    
    if (modal && modalTitle && modalBody) {
        modalTitle.textContent = widget.title;
        
        // Clone widget content for fullscreen
        const clonedWidget = widgetElement.cloneNode(true);
        clonedWidget.style.transform = 'none';
        clonedWidget.style.boxShadow = 'none';
        
        // Make chart larger in fullscreen
        const chartContainer = clonedWidget.querySelector('.chart-container');
        if (chartContainer) {
            chartContainer.style.height = '600px';
        }
        
        modalBody.innerHTML = '';
        modalBody.appendChild(clonedWidget);
        
        modal.classList.add('show');
    }
}

// Close fullscreen modal
function closeFullscreenModal() {
    const modal = document.getElementById('fullscreen-modal');
    if (modal) {
        modal.classList.remove('show');
    }
}

// Toggle fullscreen
function toggleFullscreen() {
    if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen();
    } else {
        document.exitFullscreen();
    }
}

// Theme management
function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);
}

function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'light' ? 'dark' : 'light';
    
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    updateThemeIcon(newTheme);
}

function updateThemeIcon(theme) {
    const themeToggleBtn = document.getElementById('theme-toggle');
    if (themeToggleBtn) {
        const icon = themeToggleBtn.querySelector('i');
        if (icon) {
            icon.className = theme === 'light' ? 'fas fa-moon' : 'fas fa-sun';
        }
    }
}

// Notification system
function showNotification(message, type = 'info', duration = 5000) {
    const container = document.getElementById('notification-container');
    if (!container) return;
    
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    
    notification.innerHTML = `
        <div class="notification-header">
            <div class="notification-title">${getNotificationTitle(type)}</div>
            <button class="notification-close" onclick="this.parentElement.parentElement.remove()">
                <i class="fas fa-times"></i>
            </button>
        </div>
        <div class="notification-message">${message}</div>
    `;
    
    container.appendChild(notification);
    
    // Trigger animation
    setTimeout(() => {
        notification.classList.add('show');
    }, 100);
    
    // Auto-remove after duration
    if (duration > 0) {
        setTimeout(() => {
            notification.classList.remove('show');
            setTimeout(() => {
                if (notification.parentElement) {
                    notification.remove();
                }
            }, 300);
        }, duration);
    }
}

function getNotificationTitle(type) {
    switch (type) {
        case 'success': return 'Success';
        case 'warning': return 'Warning';
        case 'error': return 'Error';
        case 'info': return 'Information';
        default: return 'Notification';
    }
}

// Enhanced error handling
function showError(message) {
    console.error(message);
    showNotification(message, 'error', 8000);
}

function showSuccess(message) {
    showNotification(message, 'success', 4000);
}

function showInfo(message) {
    showNotification(message, 'info', 5000);
}

function showWarning(message) {
    showNotification(message, 'warning', 6000);
}

// Utility functions
// Auto-refresh dashboard data every 30 seconds
setInterval(() => {
    if (currentDashboardId && dashboardData) {
        refreshDashboard();
    }
}, 30000);