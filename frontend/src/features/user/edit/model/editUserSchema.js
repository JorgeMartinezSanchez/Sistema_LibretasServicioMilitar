import { z } from "zod";
import { ROLES } from "@/entities/user";

export const editUserSchema = z.object({
  role: z.enum(Object.values(ROLES), { error: "Selecciona un rol." }),
  is_active: z.boolean(),
});
