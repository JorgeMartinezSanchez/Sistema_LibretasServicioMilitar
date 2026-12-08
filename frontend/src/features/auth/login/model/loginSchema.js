import { z } from "zod";

export const loginSchema = z.object({
  email: z.string().trim().min(1, "Ingresa tu correo electrónico.").pipe(z.email("Correo electrónico inválido.")),
  password: z.string().min(1, "Ingresa tu contraseña."),
});
