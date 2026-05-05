import React, { useState, useEffect } from 'react';
import './Affiliations.css';

function Affiliations() {
  const [affiliations, setAffiliations] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [editingAffiliation, setEditingAffiliation] = useState(null);
  const [formData, setFormData] = useState({
    parent_customer_id: '',
    affiliate_customer_id: '',
    relationship_type: '',
    notes: ''
  });

  const API_URL = process.env.REACT_APP_API_URL || '/api/v1';

  useEffect(() => {
    fetchAffiliations();
    fetchCustomers();
  }, []);

  const fetchAffiliations = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await fetch(`${API_URL}/affiliations/?skip=0&limit=100`);
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      
      const data = await response.json();
      const affiliationsArray = data.items || (Array.isArray(data) ? data : []);
      setAffiliations(affiliationsArray);
    } catch (error) {
      console.error('Error fetching affiliations:', error);
      setError(error.message);
    } finally {
      setLoading(false);
    }
  };

  const fetchCustomers = async () => {
    try {
      const response = await fetch(`${API_URL}/customers/?skip=0&limit=100`);
      const data = await response.json();
      const customersArray = Array.isArray(data) ? data : (data.items || []);
      setCustomers(customersArray);
    } catch (error) {
      console.error('Error fetching customers:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.parent_customer_id || !formData.affiliate_customer_id) {
      alert('Please select both parent and affiliate customers');
      return;
    }
    
    try {
      let response;
      if (editingAffiliation) {
        response = await fetch(`${API_URL}/affiliations/${editingAffiliation.affiliation_id}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(formData)
        });
      } else {
        response = await fetch(`${API_URL}/affiliations/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(formData)
        });
      }
      
      if (response.ok) {
        alert(editingAffiliation ? 'Affiliation updated!' : 'Affiliation created!');
        setShowForm(false);
        setEditingAffiliation(null);
        resetForm();
        fetchAffiliations();
      } else {
        const errorData = await response.json();
        alert(errorData.detail || 'Failed to save affiliation');
      }
    } catch (err) {
      console.error('Error saving affiliation:', err);
      alert('Error saving affiliation: ' + err.message);
    }
  };

  const handleEdit = (affiliation) => {
    setEditingAffiliation(affiliation);
    setFormData({
      parent_customer_id: affiliation.parent_customer_id || '',
      affiliate_customer_id: affiliation.affiliate_customer_id || '',
      relationship_type: affiliation.relationship_type || '',
      notes: affiliation.notes || ''
    });
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this affiliation?')) {
      try {
        const response = await fetch(`${API_URL}/affiliations/${id}`, {
          method: 'DELETE'
        });
        
        if (response.ok) {
          alert('Affiliation deleted successfully');
          fetchAffiliations();
        } else {
          alert('Failed to delete affiliation');
        }
      } catch (err) {
        alert('Error deleting affiliation: ' + err.message);
      }
    }
  };

  const resetForm = () => {
    setFormData({
      parent_customer_id: '',
      affiliate_customer_id: '',
      relationship_type: '',
      notes: ''
    });
  };

  const getCustomerName = (customerId) => {
    const customer = customers.find(c => c.customer_id === customerId);
    return customer ? customer.customer_name : 'Unknown';
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Loading affiliations...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="error-container">
        <h2>Error Loading Affiliations</h2>
        <p>{error}</p>
        <button onClick={fetchAffiliations} className="btn-primary">Retry</button>
      </div>
    );
  }

  return (
    <div className="affiliations-container">
      <div className="affiliations-header">
        <div>
          <h1>Affiliations Management</h1>
          <p style={{ color: 'white', opacity: 0.9 }}>Manage customer business relationships</p>
        </div>
        <button className="btn-add" onClick={() => setShowForm(true)}>
          + Add Affiliation
        </button>
      </div>

      {showForm && (
        <div className="modal-overlay" onClick={() => { setShowForm(false); setEditingAffiliation(null); resetForm(); }}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>{editingAffiliation ? 'Edit Affiliation' : 'Add New Affiliation'}</h2>
              <button className="modal-close" onClick={() => { setShowForm(false); setEditingAffiliation(null); resetForm(); }}>×</button>
            </div>
            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label>Parent Customer *</label>
                <select
                  value={formData.parent_customer_id}
                  onChange={(e) => setFormData({...formData, parent_customer_id: e.target.value})}
                  required
                >
                  <option value="">Select Parent Customer</option>
                  {customers.map(customer => (
                    <option key={customer.customer_id} value={customer.customer_id}>
                      {customer.customer_name}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label>Affiliate Customer *</label>
                <select
                  value={formData.affiliate_customer_id}
                  onChange={(e) => setFormData({...formData, affiliate_customer_id: e.target.value})}
                  required
                >
                  <option value="">Select Affiliate Customer</option>
                  {customers.map(customer => (
                    <option key={customer.customer_id} value={customer.customer_id}>
                      {customer.customer_name}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label>Relationship Type</label>
                <input
                  type="text"
                  value={formData.relationship_type}
                  onChange={(e) => setFormData({...formData, relationship_type: e.target.value})}
                  placeholder="e.g., Strategic Partner, Vendor, Customer"
                />
              </div>

              <div className="form-group">
                <label>Notes</label>
                <textarea
                  value={formData.notes}
                  onChange={(e) => setFormData({...formData, notes: e.target.value})}
                  rows="3"
                  placeholder="Additional notes about this relationship..."
                />
              </div>

              <div className="form-actions">
                <button type="submit" className="btn-save">
                  {editingAffiliation ? 'Update' : 'Create'}
                </button>
                <button type="button" className="btn-cancel" onClick={() => { setShowForm(false); setEditingAffiliation(null); resetForm(); }}>
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      <div className="table-container">
        <table className="affiliations-table">
          <thead>
            <tr>
              <th>Parent Customer</th>
              <th>Affiliate Customer</th>
              <th>Relationship Type</th>
              <th>Notes</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {affiliations.length === 0 ? (
              <tr>
                <td colSpan="5" className="empty-state">
                  <div className="empty-icon">🤝</div>
                  <p>No affiliations found</p>
                  <button className="btn-add-empty" onClick={() => setShowForm(true)}>
                    Add Your First Affiliation
                  </button>
                </td>
              </tr>
            ) : (
              affiliations.map((affiliation) => (
                <tr key={affiliation.affiliation_id}>
                  <td className="customer-name-cell">
                    <strong>{affiliation.parent_customer_name || getCustomerName(affiliation.parent_customer_id)}</strong>
                   </td>
                  <td className="customer-name-cell">
                    <strong>{affiliation.affiliate_customer_name || getCustomerName(affiliation.affiliate_customer_id)}</strong>
                   </td>
                  <td>{affiliation.relationship_type || '-'}</td>
                  <td>{affiliation.notes || '-'}</td>
                  <td className="actions-cell">
                    <button className="btn-edit" onClick={() => handleEdit(affiliation)}>✏️ Edit</button>
                    <button className="btn-delete" onClick={() => handleDelete(affiliation.affiliation_id)}>🗑️ Delete</button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default Affiliations;

