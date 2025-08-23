import { env } from "~/env";

interface TokenRequest {
  user_id: string;
  email: string;
  name?: string;
}

interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export async function generateApiToken(
  userId: string,
  email: string,
  name?: string | null
): Promise<string | null> {
  try {
    console.log("Generating API token for:", { userId, email, name });
    
    const response = await fetch(`${env.BACKEND_URL}/api/v1/auth/token`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        user_id: userId,
        email,
        name: name || undefined,
      } as TokenRequest),
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("Failed to generate API token:", {
        status: response.status,
        statusText: response.statusText,
        error: errorText,
        userId,
        email
      });
      return null;
    }

    const data: TokenResponse = await response.json();
    return data.access_token;
  } catch (error) {
    console.error("Error generating API token:", error);
    return null;
  }
}