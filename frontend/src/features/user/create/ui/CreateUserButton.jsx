import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { ROLE_OPTIONS } from "@/entities/user";
import { applyServerErrors } from "@/shared/lib";
import { Button, Field, Modal } from "@/shared/ui";
import { CREATE_USER_FIELDS, createUserSchema } from "../model/createUserSchema";
import { useCreateUser } from "../model/useCreateUser";

const EMPTY = { username: "", first_name: "", last_name: "", email: "", role: "" };

export function CreateUserButton() {
  const [open, setOpen] = useState(false);
  const mutation = useCreateUser();
  const {
    register,
    handleSubmit,
    setError,
    reset,
    formState: { errors, isSubmitting },
  } = useForm({ resolver: zodResolver(createUserSchema), defaultValues: EMPTY });

  // Al cerrar no se borra el formulario: si el usuario lo reabre, sigue lo que escribió.
  const close = () => setOpen(false);

  const onSubmit = handleSubmit(async (values) => {
    try {
      await mutation.mutateAsync(values);
      reset(EMPTY);
      close();
    } catch (error) {
      applyServerErrors(error, setError, CREATE_USER_FIELDS);
    }
  });

  return (
    <>
      <Button onClick={() => setOpen(true)}>+ Nuevo usuario</Button>
      <Modal
        open={open}
        title="Nuevo usuario"
        onClose={close}
        footer={
          <>
            <Button variant="secondary" onClick={close}>
              Cancelar
            </Button>
            <Button type="submit" form="create-user-form" loading={isSubmitting}>
              Crear usuario
            </Button>
          </>
        }
      >
        <form id="create-user-form" className="ui-form" onSubmit={onSubmit} noValidate>
          {errors.root?.server && (
            <p className="ui-form__alert" role="alert">
              {errors.root.server.message}
            </p>
          )}
          <div className="ui-form__row">
            <Field label="Nombre" error={errors.first_name?.message}>
              {(a11y) => <input {...a11y} autoComplete="given-name" {...register("first_name")} />}
            </Field>
            <Field label="Apellidos" error={errors.last_name?.message}>
              {(a11y) => <input {...a11y} autoComplete="family-name" {...register("last_name")} />}
            </Field>
          </div>
          <Field label="Usuario" error={errors.username?.message} hint="Se usará para iniciar sesión.">
            {(a11y) => <input {...a11y} autoComplete="off" {...register("username")} />}
          </Field>
          <Field label="Correo electrónico" error={errors.email?.message}>
            {(a11y) => <input {...a11y} type="email" autoComplete="email" {...register("email")} />}
          </Field>
          <Field label="Rol" error={errors.role?.message}>
            {(a11y) => (
              <select {...a11y} {...register("role")}>
                <option value="">Selecciona…</option>
                {ROLE_OPTIONS.map((r) => (
                  <option key={r.value} value={r.value}>
                    {r.label}
                  </option>
                ))}
              </select>
            )}
          </Field>
        </form>
      </Modal>
    </>
  );
}
