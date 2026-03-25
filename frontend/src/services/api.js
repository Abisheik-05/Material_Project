const API_URL = 'http://127.0.0.1:8000';

const getAuthHeaders = () => {
  const token = localStorage.getItem('token');
  return {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${token}`
  };
};

const getStoredUserEmail = () => {
  const userStr = localStorage.getItem('user');
  if (!userStr) return null;

  try {
    const user = JSON.parse(userStr);
    return user?.email || null;
  } catch (error) {
    console.error('Failed to parse stored user:', error);
    return null;
  }
};

export const materialService = {
  generateMaterials: async (payload) => {
    try {
      const response = await fetch(`${API_URL}/generate-material`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        throw new Error('Failed to generate materials');
      }

      return await response.json();
    } catch (error) {
      console.error('API Error:', error);
      throw error;
    }
  },

  predictProperties: async (composition) => {
    try {
      const response = await fetch(`${API_URL}/predict`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({ composition }),
      });

      if (!response.ok) {
        throw new Error('Failed to predict properties');
      }

      return await response.json();
    } catch (error) {
      console.error('API Error:', error);
      throw error;
    }
  },

  saveResults: async (payload) => {
    try {
      const response = await fetch(`${API_URL}/save-results`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || 'Failed to save generated results');
      }

      return await response.json();
    } catch (error) {
      console.error('Save Results Error:', error);
      throw error;
    }
  },

  getUserHistory: async (email) => {
    try {
      const response = await fetch(`${API_URL}/history/${encodeURIComponent(email)}`, {
        method: 'GET',
        headers: getAuthHeaders(),
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || 'Failed to fetch history');
      }

      return await response.json();
    } catch (error) {
      console.error('History Error:', error);
      throw error;
    }
  },

  getStructuralNeighbors: async (composition) => {
    try {
      const response = await fetch(`${API_URL}/structural-neighbors/${encodeURIComponent(composition)}`, {
        method: 'GET',
        headers: getAuthHeaders(),
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || 'Failed to fetch structural neighbors');
      }

      return await response.json();
    } catch (error) {
      console.error('Structural Neighbors Error:', error);
      throw error;
    }
  },

  getMaterialStructure: async (composition) => {
    try {
      const response = await fetch(`${API_URL}/material-structure/${encodeURIComponent(composition)}`, {
        method: 'GET',
        headers: getAuthHeaders(),
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || 'Failed to fetch material structure');
      }

      return await response.json();
    } catch (error) {
      console.error('Material Structure Error:', error);
      throw error;
    }
  }
};

export const authService = {
  registerUser: async (payload) => {
    try {
      const response = await fetch(`${API_URL}/api/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || 'Registration failed');
      }

      return await response.json();
    } catch (error) {
      throw error;
    }
  },

  loginUser: async (payload) => {
    try {
      const response = await fetch(`${API_URL}/api/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || 'Login failed');
      }

      const data = await response.json();
      localStorage.setItem('user', JSON.stringify(data.user));
      localStorage.setItem('token', data.access_token);
      return data;
    } catch (error) {
      throw error;
    }
  },
  
  logoutUser: () => {
    localStorage.removeItem('user');
    localStorage.removeItem('token');
  },
  
  getCurrentUser: () => {
    const userStr = localStorage.getItem('user');
    if (userStr) return JSON.parse(userStr);
    return null;
  },

  getCurrentUserEmail: () => getStoredUserEmail()
};
