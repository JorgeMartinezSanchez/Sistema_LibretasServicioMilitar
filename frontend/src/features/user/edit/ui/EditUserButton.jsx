import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { ROLE_OPTIONS } from "@/entities/user";
import { applyServerErrors } from "@/shared/lib";
import { Button, Field, Modal } from "@/shared/ui";
import { editUserSchema } from "../model/editUserSchema";
import { useUpdateUser } from "../model/useUpdateUser";

/** Botón "Editar" de una fila: cambia el rol y activa/desactiva la cuenta. */
export function EditUserButton({ user }) {
  const [open, setOpen] = useState(false);
  const mutation = useUpdateUser();
  const {
    register,
    handleSubmit,
    setError,
    reset,
    formState: { errors, isSubmitting, isDirty },
  } = useForm({
    resolver: zodResolver(editUserSchema),
    values: { role: user.role, is_active: user.is_active },
  });

  const close = () => {
    setOpen(false);
    reset();
  };

  const onSubmit = handleSubmit(async (values) => {
    try {
      await mutation.mutateAsync({ id: user.id, data: values });
      setOpen(false);
    } catch (error) {
      applyServerErrors(error, setError, ["role", "is_active"]);
    }
  });

  return (
    <>
      <Button variant="secondary" onClick={() => setOpen(true)} aria-label={`Editar a ${user.username}`}>
        Editar
      </Button>
      <Modal
        open={open}
        title={`Editar a ${user.full_name || user.username}`}
        onClose={close}
        footer={
          <>
            <Button variant="secondary" onClick={close}>
              Cancelar
            </Button>
            <Button type="submit" form={`edit-user-${user.id}`} loading={isSubmitting} disabled={!isDirty}>
              Guardar cambios
            </Button>
          </>
        }
      >
        <form id={`edit-user-${user.id}`} className="ui-form" onSubmit={onSubmit} noValidate>
          {errors.root?.server && (
            <p className="ui-form__alert" role="alert">
              {errors.root.server.message}
            </p>
          )}
          <p style={{ margin: 0 }}>
            <strong>{user.username}</strong> · {user.email}
          </p>
          <Field label="Rol" error={errors.role?.message} hint={user.role === "ADMIN" ? "El único administrador no puede reasignarse desde este formulario." : undefined}>
            {(a11y) => (
              <select {...a11y} {...register("role")} disabled={user.role === "ADMIN"}>
                {user.role === "ADMIN" && <option value="ADMIN">Administrador</option>}
                {ROLE_OPTIONS.filter((r) => r.value !== "ADMIN").map((r) => (
                  <option key={r.value} value={r.value}>
                    {r.label}
                  </option>
                ))}
              </select>
            )}
          </Field>
          <label className="ui-checkbox">
            <input type="checkbox" {...register("is_active")} />
            Cuenta activa
          </label>
        </form>
      </Modal>
    </>
  );
}
