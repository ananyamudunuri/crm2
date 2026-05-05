import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useAuth } from '../../context/AuthContext';
import './UserManagement.css';

function UserManagement() {
  const { isAdmin, user: currentUser, token } = useAuth();
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [error, setError] = useState(null);
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    full_name: '',
    role: 'USER'
  });

  useEffect(() => {
    if (isAdmin) {
      fetchUsers();
    }
  }, [isAdmin]);

  const fetchUsers = async () => {
    try {
      setLoading(true);
      const response = await axios.get('/auth/users');
      setUsers(Array.isArray(response.data) ? response.data : []);
      setError(null);
    } catch (error) {
      console.error('Failed to fetch users:', error);
      setError(error.response?.data?.detail || 'Failed to fetch users');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.username || !formData.email || !formData.password || !formData.full_name) {
      alert('Please fill in all required fields');
      return;
    }
    
    try {
      const response = await axios.post('/auth/register', formData);
      if (response.data) {
        alert('User created successfully!');
        setShowModal(false);
        setFormData({
          username: '',
          email: '',
          password: '',
          full_name: '',
          role: 'USER'
        });
        fetchUsers();
      }
    } catch (error) {
      console.error('Create user error:', error);
      alert(error.response?.data?.detail || 'Failed to create user');
    }
  };

  const handleToggleStatus = async (userId, currentStatus) => {
    const action = currentStatus ? 'deactivate' : 'activate';
    const confirmMsg = currentStatus 
      ? 'Are you sure you want to deactivate this user?' 
      : 'Are you sure you want to activate this user?';
    
    if (window.confirm(confirmMsg)) {
      try {
        await axios.post(`/auth/users/${userId}/${action}`);
        alert(`User ${action}d successfully`);
        fetchUsers();
      } catch (error) {
        console.error('Error toggling user status:', error);
        alert(error.response?.data?.detail || 'Failed to update user status');
      }
    }
  };

  const handleDeleteUser = async (userId, username) => {
    if (userId === currentUser?.user_id) {
      alert('You cannot delete your own account');
      return;
    }
    
    if (window.confirm(`Are you sure you want to permanently delete user "${username}"? This action cannot be undone.`)) {
      try {
        await axios.delete(`/auth/users/${userId}`);
        alert('User deleted successfully');
        fetchUsers();
      } catch (error) {
        console.error('Error deleting user:', error);
        alert(error.response?.data?.detail || 'Failed to delete user');
      }
    }
  };

  const handleResetPassword = async (userId, username) => {
    const newPassword = prompt(`Enter new password for user "${username}":`);
    if (newPassword && newPassword.length >= 4) {
      try {
        await axios.put(`/auth/users/${userId}`, { password: newPassword });
        alert('Password reset successfully');
      } catch (error) {
        console.error('Error resetting password:', error);
        alert(error.response?.data?.detail || 'Failed to reset password');
      }
    } else if (newPassword) {
      alert('Password must be at least 4 characters');
    }
  };

  const handleChangeRole = async (userId, newRole) => {
    if (userId === currentUser?.user_id) {
      alert('You cannot change your own role');
      return;
    }
    
    try {
      await axios.put(`/auth/users/${userId}`, { role: newRole });
      alert(`Role updated to ${newRole}`);
      fetchUsers();
    } catch (error) {
      console.error('Error changing role:', error);
      alert(error.response?.data?.detail || 'Failed to change role');
    }
  };

  const handleCancel = () => {
    setShowModal(false);
    setFormData({
      username: '',
      email: '',
      password: '',
      full_name: '',
      role: 'USER'
    });
  };

  const getRoleBadgeClass = (role) => {
    switch(role) {
      case 'ADMIN': return 'role-admin';
      case 'MANAGER': return 'role-manager';
      default: return 'role-user';
    }
  };

  if (!isAdmin) {
    return (
      <div className="access-denied">
        <div className="access-denied-icon">🔒</div>
        <h2>Access Denied</h2>
        <p>Admin privileges required to access this page.</p>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Loading users...</p>
      </div>
    );
  }

  return (
    <div className="user-management-container">
      <div className="user-management-header">
        <div>
          <h1>User Management</h1>
          <p>Manage system users, roles, and permissions</p>
        </div>
        <button className="btn-add-user" onClick={() => setShowModal(true)}>
          + Add New User
        </button>
      </div>

      {error && (
        <div className="error-message">
          ⚠️ Error: {error}
          <button onClick={fetchUsers}>Retry</button>
        </div>
      )}

      <div className="table-container">
        <table className="users-table">
          <thead>
            <tr>
              <th>Username</th>
              <th>Email</th>
              <th>Full Name</th>
              <th>Role</th>
              <th>Status</th>
              <th>Created At</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {users.length === 0 ? (
              <tr>
                <td colSpan="7" className="empty-state">
                  <div className="empty-icon">👥</div>
                  <p>No users found</p>
                </td>
              </tr>
            ) : (
              users.map(user => (
                <tr key={user.user_id} className={!user.is_active ? 'inactive-row' : ''}>
                  <td>
                    <strong>{user.username}</strong>
                    {currentUser?.user_id === user.user_id && <span className="current-user-badge"> (You)</span>}
                  </td>
                  <td>{user.email}</td>
                  <td>{user.full_name}</td>
                  <td>
                    {currentUser?.user_id !== user.user_id ? (
                      <select
                        value={user.role}
                        onChange={(e) => handleChangeRole(user.user_id, e.target.value)}
                        className="role-select"
                      >
                        <option value="USER">👤 User</option>
                        <option value="MANAGER">📊 Manager</option>
                        <option value="ADMIN">👑 Admin</option>
                      </select>
                    ) : (
                      <span className={`role-badge ${getRoleBadgeClass(user.role)}`}>
                        {user.role}
                      </span>
                    )}
                  </td>
                  <td>
                    <span className={`status-badge ${user.is_active ? 'status-active' : 'status-inactive'}`}>
                      {user.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </td>
                  <td>{new Date(user.created_at).toLocaleDateString()}</td>
                  <td className="actions-cell">
                    {currentUser?.user_id !== user.user_id && (
                      <>
                        <button
                          className="btn-reset-password"
                          onClick={() => handleResetPassword(user.user_id, user.username)}
                          title="Reset Password"
                        >
                          🔑 Reset PW
                        </button>
                        <button
                          className={`btn-toggle-status ${user.is_active ? 'btn-deactivate' : 'btn-activate'}`}
                          onClick={() => handleToggleStatus(user.user_id, user.is_active)}
                          title={user.is_active ? 'Deactivate' : 'Activate'}
                        >
                          {user.is_active ? '🔴 Disable' : '🟢 Enable'}
                        </button>
                        <button
                          className="btn-delete-user"
                          onClick={() => handleDeleteUser(user.user_id, user.username)}
                          title="Delete User"
                        >
                          🗑️ Delete
                        </button>
                      </>
                    )}
                    {currentUser?.user_id === user.user_id && (
                      <span className="self-action-note">Current user</span>
                    )}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Add User Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={handleCancel}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>Add New User</h2>
              <button className="modal-close" onClick={handleCancel}>×</button>
            </div>
            <form onSubmit={handleSubmit}>
              <div className="form-row">
                <div className="form-group">
                  <label>Username *</label>
                  <input
                    type="text"
                    value={formData.username}
                    onChange={(e) => setFormData({...formData, username: e.target.value})}
                    required
                    placeholder="Enter username"
                  />
                </div>
                <div className="form-group">
                  <label>Email *</label>
                  <input
                    type="email"
                    value={formData.email}
                    onChange={(e) => setFormData({...formData, email: e.target.value})}
                    required
                    placeholder="user@example.com"
                  />
                </div>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>Full Name *</label>
                  <input
                    type="text"
                    value={formData.full_name}
                    onChange={(e) => setFormData({...formData, full_name: e.target.value})}
                    required
                    placeholder="Full name"
                  />
                </div>
                <div className="form-group">
                  <label>Password *</label>
                  <input
                    type="password"
                    value={formData.password}
                    onChange={(e) => setFormData({...formData, password: e.target.value})}
                    required
                    placeholder="Enter password"
                  />
                </div>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>Role</label>
                  <select
                    value={formData.role}
                    onChange={(e) => setFormData({...formData, role: e.target.value})}
                  >
                    <option value="USER">👤 User</option>
                    <option value="MANAGER">📊 Manager</option>
                    <option value="ADMIN">👑 Admin</option>
                  </select>
                </div>
              </div>

              <div className="form-actions">
                <button type="submit" className="btn-save">
                  Create User
                </button>
                <button type="button" className="btn-cancel" onClick={handleCancel}>
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default UserManagement;
