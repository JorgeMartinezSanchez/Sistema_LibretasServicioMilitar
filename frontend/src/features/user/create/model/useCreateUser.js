import { useMutation, useQueryClient } from "@tanstack/react-query";
import { auditKeys } from "@/entities/audit";
import { metricsKeys } from "@/entities/metrics";
import { createUser, userKeys } from "@/entities/user";

export function useCreateUser() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: createUser,
    // Sincroniza las otras vistas sin recargar: la lista de usuarios,
    // las métricas (usuarios por rol) y la auditoría (nuevo evento).
    onSuccess: () =>
      Promise.all([
        queryClient.invalidateQueries({ queryKey: userKeys.all }),
        queryClient.invalidateQueries({ queryKey: metricsKeys.all }),
        queryClient.invalidateQueries({ queryKey: auditKeys.all }),
      ]),
  });
}
