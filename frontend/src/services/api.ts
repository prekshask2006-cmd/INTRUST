
export const API_BASE_URL = "http://127.0.0.1:8000/api/v1";

async function handleResponse(response: Response) {
  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : "The analysis request failed."
    );
  }

  return data;
}

export async function checkBackendHealth() {
  const response = await fetch(`${API_BASE_URL}/health`);

  if (!response.ok) {
    throw new Error("Backend is currently unavailable");
  }

  return response.json();
}

export async function analyzeText(
  text: string,
  claimedCompany?: string
) {
  const response = await fetch(`${API_BASE_URL}/analyze/text`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      text,
      claimed_company: claimedCompany || null,
      source_type: "internship_offer"
    })
  });

  return handleResponse(response);
}

export async function analyzeUrl(
  url: string,
  claimedCompany?: string
) {
  const response = await fetch(`${API_BASE_URL}/analyze/url`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      url,
      claimed_company: claimedCompany || null
    })
  });

  return handleResponse(response);
}

export async function analyzeDocument(
  file: File,
  claimedCompany?: string
) {
  const formData = new FormData();

  formData.append("file", file);

  if (claimedCompany) {
    formData.append("claimed_company", claimedCompany);
  }

  const response = await fetch(`${API_BASE_URL}/analyze/document`, {
    method: "POST",
    body: formData
  });

  return handleResponse(response);
}
