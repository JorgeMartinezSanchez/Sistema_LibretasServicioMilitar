import { zodResolver } from "@hookform/resolvers/zod";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { createMilitary, getAvailableMilitaries, getRanks, getUsers, ROLE_OPTIONS } from "@/entities/user";
import { applyServerErrors } from "@/shared/lib";
import { Button, Field, Modal } from "@/shared/ui";
import { CREATE_USER_FIELDS, createUserSchema } from "../model/createUserSchema";
import { useCreateUser } from "../model/useCreateUser";

const EMPTY = { militar: "", email: "", role: "", password: "" };
const EMPTY_MILITAR = { primer_nombre: "", segundo_nombre: "", apellido_paterno: "", apellido_materno: "", rango_id: "" };

export function CreateUserButton() {
  const [open, setOpen] = useState(false);
  const [agregandoMilitar, setAgregandoMilitar] = useState(false);
  const [militar, setMilitar] = useState(EMPTY_MILITAR);
  const [busquedaMilitar, setBusquedaMilitar] = useState("");
  const [errorMilitar, setErrorMilitar] = useState("");
  const mutation = useCreateUser();
  const { data: militares = [], refetch: refetchMilitares, isLoading: cargandoMilitares, error: errorMilitares } = useQuery({
    queryKey: ["available-militaries", busquedaMilitar],
    queryFn: ({ signal }) => getAvailableMilitaries({ signal, search: busquedaMilitar }), enabled: open && !agregandoMilitar,
  });
  const { data: rangos = [] } = useQuery({
    queryKey: ["military-ranks"], queryFn: ({ signal }) => getRanks({ signal }), enabled: open && agregandoMilitar,
  });
  const { data: admins } = useQuery({
    queryKey: ["users", "admin-exists"], queryFn: () => getUsers({ role: "ADMIN", page_size: 1 }), enabled: open,
  });
  const {
    register, handleSubmit, setError, reset, setValue, watch,
    formState: { errors, isSubmitting },
  } = useForm({ resolver: zodResolver(createUserSchema), defaultValues: EMPTY });
  const militarSeleccionado = watch("militar");

  const close = () => setOpen(false);
  const onSubmit = handleSubmit(async (values) => {
    try {
      const payload = { email: values.email, role: values.role, militar: Number(values.militar) };
      if (values.password) payload.password = values.password;
      await mutation.mutateAsync(payload);
      reset(EMPTY);
      close();
    } catch (error) {
      applyServerErrors(error, setError, CREATE_USER_FIELDS);
    }
  });

  const guardarMilitar = async () => {
    setErrorMilitar("");
    try {
      const nuevo = await createMilitary({ ...militar, rango_id: Number(militar.rango_id) });
      await refetchMilitares();
      setValue("militar", String(nuevo.id), { shouldValidate: true });
      setMilitar(EMPTY_MILITAR);
      setAgregandoMilitar(false);
    } catch (error) {
      setErrorMilitar(error.message || "No se pudo agregar el militar.");
    }
  };

  const roleOptions = admins === undefined || admins.count > 0
    ? ROLE_OPTIONS.filter((role) => role.value !== "ADMIN")
    : ROLE_OPTIONS;

  return (
    <>
      <Button onClick={() => setOpen(true)}>+ Crear Usuario</Button>
      <Modal open={open} title="Crear usuario" onClose={close} footer={(
        <>
          <Button variant="secondary" onClick={close}>Cancelar</Button>
          <Button type="submit" form="create-user-form" loading={isSubmitting} disabled={!militarSeleccionado || agregandoMilitar}>Crear usuario</Button>
        </>
      )}>
        <form id="create-user-form" className="ui-form" onSubmit={onSubmit} noValidate>
          {errors.root?.server && <p className="ui-form__alert" role="alert">{errors.root.server.message}</p>}
          <h3>Militar</h3>
          {!agregandoMilitar ? (
            <>
              <Field label="Buscar por nombre o apellido">
                {(a11y) => <input {...a11y} value={busquedaMilitar} onChange={(event) => setBusquedaMilitar(event.target.value)} placeholder="Ej. Jorge Martinez" />}
              </Field>
              <Field label="Selecciona un militar" error={errors.militar?.message}>
                {(a11y) => <select {...a11y} {...register("militar", { required: "Selecciona un militar." })}>
                  <option value="">Selecciona…</option>
                  {militares.map((item) => <option key={item.id} value={item.id}>
                    {item.nombre_completo} — {item.rango}
                  </option>)}
                </select>}
              </Field>
              {cargandoMilitares && <p role="status">Cargando militares desde Django…</p>}
              {errorMilitares && <p className="ui-form__alert" role="alert">No se pudieron cargar los militares: {errorMilitares.message}</p>}
              {!cargandoMilitares && !errorMilitares && militares.length === 0 && <p>No hay militares disponibles para asociar.</p>}
              {!cargandoMilitares && !errorMilitares && militares.length === 100 && <p>Mostrando hasta 100 resultados. Escribe más del nombre para afinar la búsqueda.</p>}
              <Button type="button" variant="secondary" onClick={() => setAgregandoMilitar(true)}>Agregar militar</Button>
            </>
          ) : (
            <>
              <div className="ui-form__row">
                <Field label="Primer nombre">{(a11y) => <input {...a11y} value={militar.primer_nombre} onChange={(e) => setMilitar({ ...militar, primer_nombre: e.target.value })} />}</Field>
                <Field label="Segundo nombre (opcional)">{(a11y) => <input {...a11y} value={militar.segundo_nombre} onChange={(e) => setMilitar({ ...militar, segundo_nombre: e.target.value })} />}</Field>
              </div>
              <div className="ui-form__row">
                <Field label="Apellido paterno">{(a11y) => <input {...a11y} value={militar.apellido_paterno} onChange={(e) => setMilitar({ ...militar, apellido_paterno: e.target.value })} />}</Field>
                <Field label="Apellido materno">{(a11y) => <input {...a11y} value={militar.apellido_materno} onChange={(e) => setMilitar({ ...militar, apellido_materno: e.target.value })} />}</Field>
              </div>
              <Field label="Rango">{(a11y) => <select {...a11y} value={militar.rango_id} onChange={(e) => setMilitar({ ...militar, rango_id: e.target.value })}>
                <option value="">Selecciona…</option>{rangos.map((rango) => <option key={rango.id} value={rango.id}>{rango.nombre}</option>)}
              </select>}</Field>
              {errorMilitar && <p className="ui-form__alert" role="alert">{errorMilitar}</p>}
              <Button type="button" variant="secondary" onClick={() => setAgregandoMilitar(false)}>Volver</Button>
              <Button type="button" onClick={guardarMilitar}>Guardar militar</Button>
            </>
          )}
          {militarSeleccionado && !agregandoMilitar && <>
            <h3>Datos de acceso</h3>
            <Field label="Correo electrónico" error={errors.email?.message}>{(a11y) => <input {...a11y} type="email" autoComplete="email" {...register("email")} />}</Field>
            <Field label="Contraseña" error={errors.password?.message} hint="Mínimo 8 caracteres.">
              {(a11y) => <input {...a11y} type="password" autoComplete="new-password" {...register("password")} />}
            </Field>
            <Field label="Rol" error={errors.role?.message}>{(a11y) => <select {...a11y} {...register("role")}>
              <option value="">Selecciona…</option>{roleOptions.map((role) => <option key={role.value} value={role.value}>{role.label}</option>)}
            </select>}</Field>
          </>}
        </form>
      </Modal>
    </>
  );
}
