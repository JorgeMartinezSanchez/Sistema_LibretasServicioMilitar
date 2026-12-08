import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { logout } from "@/entities/session";

export function useLogout({ redirectTo = "/login" } = {}) {
  const queryClient = useQueryClient();
  const navigate = useNavigate();

  return useMutation({
    mutationFn: async () => {
      try {
        await logout();
      } catch {
        // Aunque el backend falle, la sesión local se cierra igual.
      }
    },
    onSettled: () => {
      // Requisito: al cerrar sesión no debe quedar ningún dato en caché.
      queryClient.clear();
      navigate(redirectTo, { replace: true });
    },
  });
}
