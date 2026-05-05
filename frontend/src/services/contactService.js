// frontend/src/services/contactService.js
import api from './api';

export const getCustomerContacts = async (customerId, params = {}) => {
  try {
    const response = await api.get(`/contacts/customer/${customerId}`, { params });
    return response.data;
  } catch (error) {
    console.error('Error fetching customer contacts:', error);
    throw error;
  }
};

export const getContact = async (contactId) => {
  try {
    const response = await api.get(`/contacts/${contactId}`);
    return response.data;
  } catch (error) {
    console.error('Error fetching contact:', error);
    throw error;
  }
};

export const createContact = async (customerId, data) => {
  try {
    const response = await api.post(`/contacts/customer/${customerId}`, data);
    return response.data;
  } catch (error) {
    console.error('Error creating contact:', error);
    throw error;
  }
};

export const updateContact = async (contactId, data) => {
  try {
    const response = await api.put(`/contacts/${contactId}`, data);
    return response.data;
  } catch (error) {
    console.error('Error updating contact:', error);
    throw error;
  }
};

export const deleteContact = async (contactId) => {
  try {
    const response = await api.delete(`/contacts/${contactId}`);
    return response.data;
  } catch (error) {
    console.error('Error deleting contact:', error);
    throw error;
  }
};

export const getPrimaryContact = async (customerId) => {
  try {
    const response = await api.get(`/contacts/customer/${customerId}/primary`);
    return response.data;
  } catch (error) {
    console.error('Error fetching primary contact:', error);
    throw error;
  }
};
