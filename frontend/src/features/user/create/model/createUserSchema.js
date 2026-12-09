import { z } from "zod";
import { ROLES } from "@/entities/user";

export const createUserSchema = z.object({
  username: z
    .string()
    .trim()
    .min(3, "Mínimo 3 caracteres.")
    .max(150, "Máximo 150 caracteres.")
    .regex(/^[\w.@+-]+$/, "Solo letras, números y . @ + - _"),
  first_name: z.string().trim().min(1, "Ingresa el nombre.").max(150),
  last_name: z.string().trim().min(1, "Ingresa el apellido.").max(150),
  email: z.email("Correo electrónico inválido."),
  role: z.enum(Object.values(ROLES), { error: "Selecciona un rol." }),
  // Opcional: sin contraseña inicial la cuenta solo puede entrar con GitHub/Google.
  password: z.union([z.literal(""), z.string().min(8, "Mínimo 8 caracteres.")]),
});

export const CREATE_USER_FIELDS = Object.keys(createUserSchema.shape);
