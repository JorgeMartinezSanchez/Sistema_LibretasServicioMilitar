import { MutationCache, QueryCache, QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { sessionKeys } from "@/entities/session";

function createQueryClient() {
  // Si cualquier petición responde 401 (sesión vencida), se marca la sesión
  // como cerrada: RequireRole redirige al login y se limpia la caché.
  const onError = (error) => {
    if (error?.status === 401) {
      queryClient.clear();
      queryClient.setQueryData(sessionKeys.me, null);
    }
  };

  const queryClient = new QueryClient({
    queryCache: new QueryCache({ onError }),
    mutationCache: new MutationCache({ onError }),
    defaultOptions: {
      queries: {
        staleTime: 30_000,
        refetchOnWindowFocus: true,
        // Solo se reintentan errores de red o del servidor, nunca 4xx.
        retry: (failureCount, error) => failureCount < 2 && (!error?.status || error.status >= 500),
      },
      mutations: { retry: false },
    },
  });
  return queryClient;
}

const queryClient = createQueryClient();

export function QueryProvider({ children }) {
  return <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>;
}
