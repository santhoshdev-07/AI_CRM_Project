import axios from "axios";

const API_URL = "http://127.0.0.1:8000/api/leads";

export const getLeads = async () => {
    const response = await axios.get(API_URL);
    return response.data;
};

export const updateLeadStage = async (leadId, stage) => {
    const response = await axios.patch(
        `${API_URL}/${leadId}/stage`,
        {
            stage: stage,
        }
    );

    return response.data;
};