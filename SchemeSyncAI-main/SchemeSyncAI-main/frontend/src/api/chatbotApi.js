import axiosClient from './axiosClient';

export const chatbotApi = {
  sendQuery: async (query, history = [], context = {}) => {
    const res = await axiosClient.post('/chatbot/query/', {
      query,
      history,
      context
    });
    return res.data;
  }
};
