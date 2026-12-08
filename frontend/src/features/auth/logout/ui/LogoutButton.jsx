import { Button } from "@/shared/ui";
import { useLogout } from "../model/useLogout";

export function LogoutButton({ variant = "ghost", className }) {
  const { mutate, isPending } = useLogout();
  return (
    <Button variant={variant} className={className} onClick={() => mutate()} loading={isPending}>
      Cerrar sesión
    </Button>
  );
}
