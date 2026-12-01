export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
    const response = await fetch(`/api${path}`, { ...init, headers: { ...(init.body instanceof FormData ? {} : { "Content-Type": "application/json" }), ...init.headers } });
    const value = await response.json();
    if (!response.ok)
        throw new Error(value.message || "We couldn’t complete that. Please try again.");
    return value;
}
