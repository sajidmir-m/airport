// Settings JavaScript

// DOM Elements - initialized in DOMContentLoaded
let dashboardsListEl;
let dataSourcesListEl;
let createDashboardFormEl;
let systemSettingsFormEl;
let createDashboardModalEl;
let editDashboardModalEl;
let editDashboardFormEl;

// Initialize settings page
document.addEventListener('DOMContentLoaded', () => {
    // Initialize DOM elements
    dashboardsListEl = document.getElementById('dashboards-list');
    dataSourcesListEl = document.getElementById('data-sources-list');
    createDashboardFormEl = document.getElementById('create-dashboard-form');
    systemSettingsFormEl = document.getElementById('system-settings-form');
    createDashboardModalEl = document.getElementById('create-dashboard-modal');
    editDashboardModalEl = document.getElementById('edit-dashboard-modal');
    editDashboardFormEl = document.getElementById('edit-dashboard-form');

    // Load dashboards
    loadDashboards();
    
    // Load data sources
    loadDataSources();
    
    // Load system settings
    loadSystemSettings();
    
    // Event listeners
    const createDashboardBtn = document.getElementById('create-dashboard-btn');
    if (createDashboardBtn) {
        createDashboardBtn.addEventListener('click', openCreateDashboardModal);
    } else {
        console.error('Create dashboard button not found');
    }
    
    if (createDashboardFormEl) {
        createDashboardFormEl.addEventListener('submit', handleCreateDashboardSubmit);
    } else {
        console.error('Create dashboard form not found');
    }
    
    if (editDashboardFormEl) {
        editDashboardFormEl.addEventListener('submit', handleEditDashboardSubmit);
    } else {
        console.error('Edit dashboard form not found');
    }
    
    if (systemSettingsFormEl) {
        systemSettingsFormEl.addEventListener('submit', handleSystemSettingsSubmit);
    } else {
        console.error('System settings form not found');
    }
    
    // Close modals when clicking outside
    window.addEventListener('click', (event) => {
        if (event.target === createDashboardModalEl) {
            closeCreateDashboardModal();
        } else if (event.target === editDashboardModalEl) {
            closeEditDashboardModal();
        }
    });
    
    // Close modals with X buttons
    const closeModalButtons = document.querySelectorAll('.close-modal');
    if (closeModalButtons.length > 0) {
        closeModalButtons.forEach(button => {
            button.addEventListener('click', (event) => {
                const modal = event.target.closest('.modal');
                if (modal) {
                    modal.style.display = 'none';
                }
            });
        });
    }
});

// Load dashboards
async function loadDashboards() {
    try {
        // Show loading indicator
        dashboardsListEl.innerHTML = '<div class="loading-spinner"></div>';
        
        // Fetch dashboards
        const response = await fetch('/api/dashboards');
        
        if (!response.ok) {
            throw new Error(`Failed to load dashboards: ${response.statusText}`);
        }
        
        const data = await response.json();
        const dashboards = Array.isArray(data) ? data : (data.dashboards || []);
        
        // Render dashboards
        renderDashboards(dashboards);
    } catch (error) {
        console.error('Error loading dashboards:', error);
        dashboardsListEl.innerHTML = `
            <div class="error-message">
                <p>Failed to load dashboards. Please try again.</p>
                <button class="btn primary" onclick="loadDashboards()">Retry</button>
            </div>
        `;
    }
}

// Render dashboards
function renderDashboards(dashboards) {
    if (dashboards.length === 0) {
        dashboardsListEl.innerHTML = `
            <div class="empty-state">
                <p>No dashboards found. Create your first dashboard to get started.</p>
            </div>
        `;
        return;
    }
    
    // Create dashboard cards
    const dashboardsHTML = dashboards.map(dashboard => `
        <div class="dashboard-card" data-id="${dashboard.id}">
            <div class="dashboard-card-header">
                <h3>${dashboard.name}</h3>
                <div class="dashboard-actions">
                    <button class="btn icon edit-dashboard-btn" title="Edit Dashboard" data-id="${dashboard.id}">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn icon delete-dashboard-btn" title="Delete Dashboard" data-id="${dashboard.id}">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
            <p class="dashboard-description">${dashboard.description || 'No description'}</p>
            <div class="dashboard-meta">
                <span>${dashboard.widgets?.length || 0} widgets</span>
                <span>Last updated: ${formatDate(dashboard.last_updated || dashboard.updated_at)}</span>
            </div>
            <div class="dashboard-footer">
                <a href="/dashboard/${dashboard.id}" class="btn primary">View Dashboard</a>
            </div>
        </div>
    `).join('');
    
    dashboardsListEl.innerHTML = dashboardsHTML;
    
    // Add event listeners to edit and delete buttons
    document.querySelectorAll('.edit-dashboard-btn').forEach(button => {
        button.addEventListener('click', () => {
            const dashboardId = button.getAttribute('data-id');
            openEditDashboardModal(dashboardId);
        });
    });
    
    document.querySelectorAll('.delete-dashboard-btn').forEach(button => {
        button.addEventListener('click', () => {
            const dashboardId = button.getAttribute('data-id');
            confirmDeleteDashboard(dashboardId);
        });
    });
}

// Load data sources
async function loadDataSources() {
    try {
        // Show loading indicator
        dataSourcesListEl.innerHTML = '<div class="loading-spinner"></div>';
        
        // Fetch data sources
        const response = await fetch('/api/data_sources');
        
        if (!response.ok) {
            throw new Error(`Failed to load data sources: ${response.statusText}`);
        }
        
        const dataSources = await response.json();
        
        // Render data sources
        renderDataSources(dataSources);
    } catch (error) {
        console.error('Error loading data sources:', error);
        dataSourcesListEl.innerHTML = `
            <div class="error-message">
                <p>Failed to load data sources. Please try again.</p>
                <button class="btn primary" onclick="loadDataSources()">Retry</button>
            </div>
        `;
    }
}

// Render data sources
function renderDataSources(dataSources) {
    if (!dataSources || dataSources.length === 0) {
        dataSourcesListEl.innerHTML = `
            <div class="empty-state">
                <p>No data sources available.</p>
            </div>
        `;
        return;
    }
    
    // Create data source list
    const dataSourcesHTML = dataSources.map(source => `
        <div class="data-source-item">
            <div class="data-source-header">
                <h3>${source.name}</h3>
                <span class="data-source-status ${source.status === 'active' ? 'status-active' : 'status-inactive'}">
                    ${source.status}
                </span>
            </div>
            <p class="data-source-description">${source.description || 'No description'}</p>
            <div class="data-source-meta">
                <span>Type: ${source.type}</span>
                <span>Last updated: ${formatDate(source.last_updated)}</span>
            </div>
            <div class="data-source-metrics">
                <div class="metric">
                    <span class="metric-value">${source.metrics?.data_points || 0}</span>
                    <span class="metric-label">Data Points</span>
                </div>
                <div class="metric">
                    <span class="metric-value">${source.metrics?.refresh_rate || 'N/A'}</span>
                    <span class="metric-label">Refresh Rate</span>
                </div>
            </div>
        </div>
    `).join('');
    
    dataSourcesListEl.innerHTML = dataSourcesHTML;
}

// Load system settings
async function loadSystemSettings() {
    try {
        // Fetch system settings
        const response = await fetch('/api/settings');
        
        if (!response.ok) {
            throw new Error(`Failed to load system settings: ${response.statusText}`);
        }
        
        const settings = await response.json();
        
        // Populate form fields
        document.getElementById('default-refresh-interval').value = settings.default_refresh_interval || 60;
        document.getElementById('theme').value = settings.theme || 'light';
        document.getElementById('data-retention-days').value = settings.data_retention_days || 30;
    } catch (error) {
        console.error('Error loading system settings:', error);
        alert('Failed to load system settings. Please try again later.');
    }
}

// Open create dashboard modal
function openCreateDashboardModal() {
    const modal = document.getElementById('create-dashboard-modal');
    modal.style.display = 'block';
}

// Close create dashboard modal
function closeCreateDashboardModal() {
    const modal = document.getElementById('create-dashboard-modal');
    modal.style.display = 'none';
    document.getElementById('create-dashboard-form').reset();
}

// Handle create dashboard form submit
async function handleCreateDashboardSubmit(event) {
    event.preventDefault();
    
    // Get form data
    const formData = new FormData(createDashboardFormEl);
    const data = {
        name: formData.get('name'),
        description: formData.get('description') || '',
        layout: formData.get('layout') || 'grid'
    };
    
    try {
        // Show loading state
        const submitBtn = createDashboardFormEl.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Creating...';
        submitBtn.disabled = true;
        
        // Create dashboard
        const response = await fetch('/api/dashboards', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            throw new Error(`Failed to create dashboard: ${response.statusText}`);
        }
        
        const result = await response.json();
        
        // Close modal and reload dashboards
        closeCreateDashboardModal();
        loadDashboards();
        
        // Show success message
        showNotification(`Dashboard "${result.name}" created successfully`);
        
        // Navigate to the new dashboard
        setTimeout(() => {
            window.location.href = `/dashboard/${result.id}`;
        }, 1000);
    } catch (error) {
        console.error('Error creating dashboard:', error);
        showError('Failed to create dashboard. Please try again.');
    } finally {
        // Reset button state
        const submitBtn = createDashboardFormEl.querySelector('button[type="submit"]');
        submitBtn.innerHTML = 'Create Dashboard';
        submitBtn.disabled = false;
    }
}

// Show notification
function showNotification(message, type = 'success') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    
    // Add icon based on type
    let icon = '';
    if (type === 'success') {
        icon = '<i class="fas fa-check-circle"></i>';
    } else if (type === 'error') {
        icon = '<i class="fas fa-exclamation-circle"></i>';
    } else if (type === 'info') {
        icon = '<i class="fas fa-info-circle"></i>';
    }
    
    notification.innerHTML = `${icon} <span>${message}</span>`;
    
    // Add to document
    document.body.appendChild(notification);
    
    // Show notification
    setTimeout(() => {
        notification.classList.add('show');
    }, 10);
    
    // Hide and remove after 5 seconds
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 5000);
}

// Show error
function showError(message) {
    showNotification(message, 'error');
}

// Open edit dashboard modal
async function openEditDashboardModal(dashboardId) {
    try {
        // Fetch dashboard details
        const response = await fetch(`/api/dashboards/${dashboardId}`);
        
        if (!response.ok) {
            throw new Error(`Failed to load dashboard details: ${response.statusText}`);
        }
        
        const dashboard = await response.json();
        
        // Populate form fields
        document.getElementById('edit-dashboard-id').value = dashboard.id;
        document.getElementById('edit-dashboard-name').value = dashboard.name;
        document.getElementById('edit-dashboard-description').value = dashboard.description || '';
        document.getElementById('edit-dashboard-layout').value = dashboard.layout || 'grid';
        
        // Show modal
        editDashboardModalEl.style.display = 'block';
    } catch (error) {
        console.error('Error loading dashboard details:', error);
        alert('Failed to load dashboard details. Please try again.');
    }
}

// Close edit dashboard modal
function closeEditDashboardModal() {
    editDashboardModalEl.style.display = 'none';
}

// Handle edit dashboard form submission
async function handleEditDashboardSubmit(event) {
    event.preventDefault();
    
    // Get form data
    const formData = new FormData(editDashboardFormEl);
    const dashboardId = formData.get('id');
    const dashboardData = {
        name: formData.get('name'),
        description: formData.get('description'),
        layout: formData.get('layout')
    };
    
    try {
        // Send request to update dashboard
        const response = await fetch(`/api/dashboards/${dashboardId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(dashboardData)
        });
        
        if (!response.ok) {
            throw new Error(`Failed to update dashboard: ${response.statusText}`);
        }
        
        // Close modal and reload dashboards
        closeEditDashboardModal();
        loadDashboards();
    } catch (error) {
        console.error('Error updating dashboard:', error);
        alert('Failed to update dashboard. Please try again.');
    }
}

// Confirm dashboard deletion
function confirmDeleteDashboard(dashboardId) {
    if (confirm('Are you sure you want to delete this dashboard? This action cannot be undone.')) {
        deleteDashboard(dashboardId);
    }
}

// Delete dashboard
async function deleteDashboard(dashboardId) {
    try {
        // Send request to delete dashboard
        const response = await fetch(`/api/dashboards/${dashboardId}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) {
            throw new Error(`Failed to delete dashboard: ${response.statusText}`);
        }
        
        // Reload dashboards
        loadDashboards();
    } catch (error) {
        console.error('Error deleting dashboard:', error);
        alert('Failed to delete dashboard. Please try again.');
    }
}

// Handle system settings form submission
async function handleSystemSettingsSubmit(event) {
    event.preventDefault();
    
    // Get form data
    const formData = new FormData(systemSettingsFormEl);
    const settingsData = {
        default_refresh_interval: parseInt(formData.get('default-refresh-interval')),
        theme: formData.get('theme'),
        data_retention_days: parseInt(formData.get('data-retention-days'))
    };
    
    try {
        // Send request to update settings
        const response = await fetch('/api/settings', {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(settingsData)
        });
        
        if (!response.ok) {
            throw new Error(`Failed to update settings: ${response.statusText}`);
        }
        
        alert('Settings updated successfully.');
    } catch (error) {
        console.error('Error updating settings:', error);
        alert('Failed to update settings. Please try again.');
    }
}

// Format date
function formatDate(dateString) {
    if (!dateString) return 'N/A';
    
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
}