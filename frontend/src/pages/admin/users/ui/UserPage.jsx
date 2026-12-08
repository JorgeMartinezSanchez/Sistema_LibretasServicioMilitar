import { CreateUserButton } from "@/features/user/create";
import { UsersTable } from "@/widgets/users-table";
import { PageHeader } from "@/shared/ui";

export function UsersPage() {
  return (
    <>
      <PageHeader
        title="Usuarios y roles"
        description="Crea cuentas, asigna roles y activa o desactiva usuarios."
        actions={<CreateUserButton />}
      />
      <UsersTable />
    </>
  );
}
