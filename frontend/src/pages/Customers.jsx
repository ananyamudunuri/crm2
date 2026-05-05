import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import './Customers.css';

function Customers() {
  const navigate = useNavigate();
  const [customers, setCustomers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [editingCustomer, setEditingCustomer] = useState(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalCustomers, setTotalCustomers] = useState(0);
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [formData, setFormData] = useState({
    customer_name: '',
    email: '',
    phone: '',
    location: '',
    industry: '',
    website: '',
    no_of_employees: '',
    established_year: '',
    status: 'ACTIVE'
  });

  const API_URL = process.env.REACT_APP_API_URL || '/api/v1';
  const pageSize = 10;

  const fetchCustomers = useCallback(async () => {
    try {
      setLoading(true);
      let url = `${API_URL}/customers/?skip=${(currentPage - 1) * pageSize}&limit=${pageSize}`;
      if (searchTerm.trim()) {
        url += `&search=${encodeURIComponent(searchTerm.trim())}`;
      }
      if (statusFilter) {
        url += `&status=${statusFilter}`;
      }
      
      const response = await fetch(url);
      if (!response.ok) throw new Error('Failed to fetch customers');
      
      const data = await response.json();
      const customersArray = Array.isArray(data) ? data : (data.items || []);
      setCustomers(customersArray);
      setTotalCustomers(data.total || customersArray.length);
      setTotalPages(Math.ceil((data.total || customersArray.length) / pageSize));
      setError(null);
    } catch (err) {
      console.error('Fetch error:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [currentPage, searchTerm, statusFilter, API_URL, pageSize]);

  useEffect(() => {
    fetchCustomers();
  }, [fetchCustomers]);

  useEffect(() => {
    setCurrentPage(1);
  }, [searchTerm, statusFilter]);

  const handleSearch = (e) => {
    e.preventDefault();
    setCurrentPage(1);
  };

  const handleClearSearch = () => {
    setSearchTerm('');
    setCurrentPage(1);
  };

  const handleStatusFilterChange = (e) => {
    setStatusFilter(e.target.value);
    setCurrentPage(1);
  };

  const resetForm = () => {
    setFormData({
      customer_name: '',
      email: '',
      phone: '',
      location: '',
      industry: '',
      website: '',
      no_of_employees: '',
      established_year: '',
      status: 'ACTIVE'
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.customer_name.trim()) {
      alert('Customer name is required');
      return;
    }
    
    try {
      let response;
      if (editingCustomer) {
        response = await fetch(`${API_URL}/customers/${editingCustomer.customer_id}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(formData)
        });
      } else {
        response = await fetch(`${API_URL}/customers/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ ...formData, created_by: 'SYSTEM' })
        });
      }
      
      if (response.ok) {
        alert(editingCustomer ? 'Customer updated successfully!' : 'Customer created successfully!');
        setShowForm(false);
        setEditingCustomer(null);
        resetForm();
        setCurrentPage(1);
        fetchCustomers();
      } else {
        const errorData = await response.json();
        alert(errorData.detail || 'Failed to save customer');
      }
    } catch (err) {
      alert('Error saving customer: ' + err.message);
    }
  };

  const handleEdit = (customer) => {
    setEditingCustomer(customer);
    setFormData({
      customer_name: customer.customer_name || '',
      email: customer.email || '',
      phone: customer.phone || '',
      location: customer.location || '',
      industry: customer.industry || '',
      website: customer.website || '',
      no_of_employees: customer.no_of_employees || '',
      established_year: customer.established_year || '',
      status: customer.status || 'ACTIVE'
    });
    setShowForm(true);
  };

  const handleCancel = () => {
    setShowForm(false);
    setEditingCustomer(null);
    resetForm();
  };

  const handleQuickDeactivate = async (id, customerName) => {
    if (window.confirm(`Are you sure you want to deactivate "${customerName}"?`)) {
      try {
        const response = await fetch(`${API_URL}/customers/${id}`, { method: 'DELETE' });
        if (response.ok) {
          alert('Customer deactivated successfully');
          fetchCustomers();
        } else {
          alert('Failed to deactivate customer');
        }
      } catch (err) {
        alert('Error deactivating customer: ' + err.message);
      }
    }
  };

  const handleQuickReactivate = async (id, customerName) => {
    if (window.confirm(`Reactivate "${customerName}"?`)) {
      try {
        const response = await fetch(`${API_URL}/customers/${id}/reactivate`, { method: 'POST' });
        if (response.ok) {
          alert('Customer reactivated successfully');
          fetchCustomers();
        } else {
          alert('Failed to reactivate customer');
        }
      } catch (err) {
        alert('Error reactivating customer: ' + err.message);
      }
    }
  };

  const handleManageContacts = (customerId) => {
    navigate(`/customers/${customerId}`);
  };

  const handleRefresh = () => {
    setCurrentPage(1);
    fetchCustomers();
  };

  if (loading && customers.length === 0) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Loading customers...</p>
      </div>
    );
  }

  // Check if filters are applied
  const hasActiveFilters = searchTerm || statusFilter;

  return (
    <div className="customers-container">
      <div className="customers-header">
        <div>
          <h1>Customer Management</h1>
          <p>Manage your customer database</p>
        </div>
        <div>
          <button className="btn-refresh" onClick={handleRefresh}>🔄 Refresh</button>
          <button className="btn-add" onClick={() => setShowForm(true)}>+ Add New Customer</button>
        </div>
      </div>

      {showForm && (
        <div className="modal-overlay" onClick={handleCancel}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>{editingCustomer ? 'Edit Customer' : 'Add New Customer'}</h2>
              <button className="modal-close" onClick={handleCancel}>×</button>
            </div>
            <form onSubmit={handleSubmit}>
              <div className="form-row">
                <div className="form-group">
                  <label>Customer Name *</label>
                  <input type="text" value={formData.customer_name} onChange={(e) => setFormData({...formData, customer_name: e.target.value})} required />
                </div>
                <div className="form-group">
                  <label>Email</label>
                  <input type="email" value={formData.email} onChange={(e) => setFormData({...formData, email: e.target.value})} />
                </div>
              </div>
              <div className="form-row">
                <div className="form-group">
                  <label>Phone</label>
                  <input type="text" value={formData.phone} onChange={(e) => setFormData({...formData, phone: e.target.value})} />
                </div>
                <div className="form-group">
                  <label>Location</label>
                  <input type="text" value={formData.location} onChange={(e) => setFormData({...formData, location: e.target.value})} />
                </div>
              </div>
              <div className="form-row">
                <div className="form-group">
                  <label>Industry</label>
                  <input type="text" value={formData.industry} onChange={(e) => setFormData({...formData, industry: e.target.value})} />
                </div>
                <div className="form-group">
                  <label>Website</label>
                  <input type="url" value={formData.website} onChange={(e) => setFormData({...formData, website: e.target.value})} />
                </div>
              </div>
              <div className="form-row">
                <div className="form-group">
                  <label>Number of Employees</label>
                  <input type="number" value={formData.no_of_employees} onChange={(e) => setFormData({...formData, no_of_employees: e.target.value})} />
                </div>
                <div className="form-group">
                  <label>Established Year</label>
                  <input type="number" value={formData.established_year} onChange={(e) => setFormData({...formData, established_year: e.target.value})} />
                </div>
              </div>
              <div className="form-row">
                <div className="form-group">
                  <label>Status</label>
                  <select value={formData.status} onChange={(e) => setFormData({...formData, status: e.target.value})}>
                    <option value="ACTIVE">Active</option>
                    <option value="INACTIVE">Inactive</option>
                    <option value="BLOCKED">Blocked</option>
                  </select>
                </div>
              </div>
              <div className="form-actions">
                <button type="submit" className="btn-save">{editingCustomer ? 'Update' : 'Create'}</button>
                <button type="button" className="btn-cancel" onClick={handleCancel}>Cancel</button>
              </div>
            </form>
          </div>
        </div>
      )}

      <div className="filters-bar">
        <form onSubmit={handleSearch} className="search-form">
          <div className="search-wrapper">
            <input type="text" placeholder="Search..." value={searchTerm} onChange={(e) => setSearchTerm(e.target.value)} className="search-input" />
            {searchTerm && <button type="button" className="clear-search" onClick={handleClearSearch}>×</button>}
          </div>
          <button type="submit" className="btn-search">Search</button>
        </form>
        <select value={statusFilter} onChange={handleStatusFilterChange} className="filter-select">
          <option value="">All Status</option>
          <option value="ACTIVE">Active</option>
          <option value="INACTIVE">Inactive</option>
          <option value="BLOCKED">Blocked</option>
        </select>
        {hasActiveFilters && (
          <button 
            className="btn-clear-filters" 
            onClick={() => {
              setSearchTerm('');
              setStatusFilter('');
              setCurrentPage(1);
            }}
          >
            Clear Filters
          </button>
        )}
      </div>

      <div className="results-count">
        {totalCustomers === 0 ? 'No customers found' : `Showing ${customers.length} of ${totalCustomers} customers`}
      </div>

      {error && <div className="error-message">Error: {error}<button onClick={fetchCustomers}>Retry</button></div>}

      {customers.length === 0 && !error ? (
        <div className="empty-state">
          <div className="empty-icon">👥</div>
          <h3>{hasActiveFilters ? 'No customers match your filters' : 'No customers found'}</h3>
          <p>{hasActiveFilters ? 'Try adjusting your search or filter criteria' : 'Get started by adding your first customer'}</p>
          {!hasActiveFilters && (
            <button className="btn-add-empty" onClick={() => setShowForm(true)}>Add Your First Customer</button>
          )}
        </div>
      ) : (
        <div className="table-container">
          <table className="customers-table">
            <thead>
              <tr><th>Name</th><th>Email</th><th>Phone</th><th>Location</th><th>Industry</th><th>Status</th><th>Actions</th></tr>
            </thead>
            <tbody>
              {customers.map(customer => (
                <tr key={customer.customer_id}>
                  <td>{customer.customer_name}</td>
                  <td>{customer.email || '-'}</td>
                  <td>{customer.phone || '-'}</td>
                  <td>{customer.location || '-'}</td>
                  <td>{customer.industry || '-'}</td>
                  <td>
                    <span className={`status-badge ${customer.status === 'ACTIVE' ? 'status-active' : customer.status === 'INACTIVE' ? 'status-inactive' : 'status-blocked'}`}>
                      {customer.status}
                    </span>
                  </td>
                  <td className="actions-cell">
                    <button className="btn-edit" onClick={() => handleEdit(customer)}>Edit</button>
                    <button className="btn-contacts" onClick={() => handleManageContacts(customer.customer_id)}>Contacts</button>
                    {customer.status === 'ACTIVE' && (
                      <button className="btn-deactivate" onClick={() => handleQuickDeactivate(customer.customer_id, customer.customer_name)}>Deactivate</button>
                    )}
                    {(customer.status === 'INACTIVE' || customer.status === 'BLOCKED') && (
                      <button className="btn-reactivate" onClick={() => handleQuickReactivate(customer.customer_id, customer.customer_name)}>Activate</button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {totalPages > 1 && (
        <div className="pagination">
          <button className="page-btn" onClick={() => setCurrentPage(1)} disabled={currentPage === 1}>First</button>
          <button className="page-btn" onClick={() => setCurrentPage(p => p - 1)} disabled={currentPage === 1}>Previous</button>
          <span className="page-info">Page {currentPage} of {totalPages}</span>
          <button className="page-btn" onClick={() => setCurrentPage(p => p + 1)} disabled={currentPage === totalPages}>Next</button>
          <button className="page-btn" onClick={() => setCurrentPage(totalPages)} disabled={currentPage === totalPages}>Last</button>
        </div>
      )}
    </div>
  );
}

export default Customers;
