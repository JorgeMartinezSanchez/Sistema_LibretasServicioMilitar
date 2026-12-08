import { useMutation, useQueryClient } from "@tanstack/react-query";
import { login, sessionKeys } from "@/entities/session";

export function useLogin() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: login,
    onSuccess: ({ user }) => {
      // Se guarda el usuario en caché: RequireRole lo ve al instante, sin otra petición.
      queryClient.setQueryData(sessionKeys.me, user);
    },
  });
}
