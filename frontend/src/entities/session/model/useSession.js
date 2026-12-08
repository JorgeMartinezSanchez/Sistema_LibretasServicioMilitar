import { useQuery } from "@tanstack/react-query";
import { getMe } from "../api/sessionApi";

export const sessionKeys = {
  me: ["session", "me"],
};

/** Usuario actual (o null si no hay sesión). Un 401 no es un error aquí. */
export function useSession() {
  const query = useQuery({
    queryKey: sessionKeys.me,
    queryFn: async ({ signal }) => {
      try {
        return await getMe({ signal });
      } catch (error) {
        if (error?.status === 401) return null;
        throw error;
      }
    },
    staleTime: 5 * 60 * 1000,
    retry: false,
  });

  return {
    user: query.data ?? null,
    isLoading: query.isPending,
    error: query.error,
    refetch: query.refetch,
  };
}
