// Users Management - Progressive Search and Filter
document.addEventListener('DOMContentLoaded', function() {
    const searchInput = document.getElementById('searchKeyword');
    const statusFilter = document.getElementById('statusFilter');
    const tableBody = document.getElementById('usersTableBody');
    
    // Debounce function for search
    function debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }
    
    // Fetch and display users
    function loadUsers() {
        const keyword = searchInput.value.trim();
        const status = statusFilter.value;
        
        // Build query string
        const params = new URLSearchParams();
        if (keyword) params.append('keyword', keyword);
        if (status) params.append('status', status);
        
        // Show loading state
        tableBody.innerHTML = '<tr><td colspan="7" class="loading">Loading users...</td></tr>';
        
        // Fetch users from API
        fetch(`/api/users?${params.toString()}`)
            .then(response => {
                if (!response.ok) {
                    throw new Error('Network response was not ok');
                }
                return response.json();
            })
            .then(users => {
                displayUsers(users);
            })
            .catch(error => {
                console.error('Error fetching users:', error);
                tableBody.innerHTML = '<tr><td colspan="7" class="loading">Error loading users. Please try again.</td></tr>';
            });
    }
    
    // Display users in table
    function displayUsers(users) {
        if (users.length === 0) {
            tableBody.innerHTML = '<tr><td colspan="7" class="loading">No users found.</td></tr>';
            return;
        }
        
        tableBody.innerHTML = users.map(user => `
            <tr>
                <td>${user.id}</td>
                <td>${escapeHtml(user.firstname)} ${escapeHtml(user.lastname)}</td>
                <td>${escapeHtml(user.email)}</td>
                <td>${user.phone ? escapeHtml(user.phone) : 'N/A'}</td>
                <td>
                    <span class="badge badge-${user.status === 'Active' ? 'success' : 'warning'}">
                        ${escapeHtml(user.status)}
                    </span>
                </td>
                <td>
                    <span class="badge badge-${user.is_admin ? 'primary' : 'secondary'}">
                        ${user.is_admin ? 'Admin' : 'User'}
                    </span>
                </td>
                <td>
                    <div class="actions">
                        ${!user.is_admin && user.status === 'Awaiting Approval' ? 
                            `<a href="/approve/${user.id}" class="btn btn-success">Approve</a>` : ''}
                        ${!user.is_admin ? 
                            `<a href="/edit/${user.id}" class="btn btn-warning">Edit</a>` : ''}
                        ${!user.is_admin ? 
                            `<button onclick="deleteUser(${user.id}, '${escapeHtml(user.firstname)} ${escapeHtml(user.lastname)}')" 
                                class="btn btn-danger">Delete</button>` : ''}
                        ${user.is_admin ? 
                            `<span style="color: #7f8c8d; font-size: 0.9rem;">Protected</span>` : ''}
                    </div>
                </td>
            </tr>
        `).join('');
    }
    
    // Escape HTML to prevent XSS
    function escapeHtml(text) {
        const map = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#039;'
        };
        return text.replace(/[&<>"']/g, m => map[m]);
    }
    
    // Delete user with confirmation
    window.deleteUser = function(userId, userName) {
        if (confirm(`Are you sure you want to delete user "${userName}"?`)) {
            // Create a form and submit it
            const form = document.createElement('form');
            form.method = 'POST';
            form.action = `/delete/${userId}`;
            document.body.appendChild(form);
            form.submit();
        }
    };
    
    // Event listeners with debounce for search
    const debouncedSearch = debounce(loadUsers, 300);
    searchInput.addEventListener('input', debouncedSearch);
    statusFilter.addEventListener('change', loadUsers);
    
    // Initial load
    loadUsers();
});
