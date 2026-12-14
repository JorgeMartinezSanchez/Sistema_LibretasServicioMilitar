import { z } from "zod";
import { ROLES } from "@/entities/user";

export const createUserSchema = z.object({
  militar: z.string().min(1, "Selecciona un militar."),
  email: z.email("Correo electrónico inválido."),
  role: z.enum(Object.values(ROLES), { error: "Selecciona un rol." }),
  // Opcional: sin contraseña inicial la cuenta solo puede entrar con GitHub/Google.
  password: z.union([z.literal(""), z.string().min(8, "Mínimo 8 caracteres.")]),
});

export const CREATE_USER_FIELDS = Object.keys(createUserSchema.shape);
