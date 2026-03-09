const API_URL = 'http://localhost:8000';

export const materialService = {
  generateMaterials: async (params) => {
    try {
      // Map frontend values to backend expected types
      const payload = {
        bandgap: parseFloat(params.bandgap),
        stability: params.stability === 'High' ? 0.9 : params.stability === 'Medium' ? 0.6 : 0.3,
        conductivity: params.conductivity === 'High' ? 1000 : params.conductivity === 'Medium' ? 10 : 0.1
      };

      const response = await fetch(`${API_URL}/generate-material`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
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
        headers: {
          'Content-Type': 'application/json',
        },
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
  }
};
