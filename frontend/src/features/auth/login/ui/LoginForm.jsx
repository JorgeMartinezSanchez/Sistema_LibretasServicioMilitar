import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { getOAuthUrl } from "@/entities/session";
import { USE_MOCKS } from "@/shared/config";
import { applyServerErrors } from "@/shared/lib";
import { Button, Field } from "@/shared/ui";
import { loginSchema } from "../model/loginSchema";
import { useLogin } from "../model/useLogin";
import "./LoginForm.css";

/**
 * Formulario de inicio de sesión (correo/contraseña + GitHub/Google).
 * Reutilizable en la app principal y en el panel de administración.
 */
export function LoginForm({ onSuccess }) {
  const loginMutation = useLogin();
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm({ resolver: zodResolver(loginSchema), defaultValues: { email: "", password: "" } });

  const onSubmit = handleSubmit(async (values) => {
    try {
      const { user } = await loginMutation.mutateAsync(values);
      onSuccess?.(user);
    } catch (error) {
      applyServerErrors(error, setError, ["email", "password"]);
    }
  });

  return (
    <div className="login-form">
      <form className="ui-form" onSubmit={onSubmit} noValidate>
        {errors.root?.server && (
          <p className="ui-form__alert" role="alert">
            {errors.root.server.message}
          </p>
        )}
        <Field label="Correo electrónico" error={errors.email?.message}>
          {(a11y) => <input {...a11y} type="email" autoComplete="email" autoFocus {...register("email")} />}
        </Field>
        <Field label="Contraseña" error={errors.password?.message}>
          {(a11y) => <input {...a11y} type="password" autoComplete="current-password" {...register("password")} />}
        </Field>
        <Button type="submit" loading={isSubmitting}>
          Iniciar sesión
        </Button>
      </form>

      <div className="login-form__divider">
        <span>o continúa con</span>
      </div>
      <div className="login-form__oauth">
        <a className="ui-button ui-button--secondary" href={getOAuthUrl("github")} aria-disabled={USE_MOCKS || undefined} onClick={(e) => USE_MOCKS && e.preventDefault()}>
          GitHub
        </a>
        <a className="ui-button ui-button--secondary" href={getOAuthUrl("google")} aria-disabled={USE_MOCKS || undefined} onClick={(e) => USE_MOCKS && e.preventDefault()}>
          Google
        </a>
      </div>
      {USE_MOCKS && (
        <p className="login-form__mock-hint">
          Modo demo (sin backend): usa <code>admin@servicio-militar.bo</code> / <code>admin123</code> o <code>supervisor@servicio-militar.bo</code> / <code>super123</code>.
          GitHub y Google se activan cuando el backend esté conectado.
        </p>
      )}
    </div>
  );
}
