import { useQuery } from "@tanstack/react-query"
import { LoginService } from "@/client"

export function useAuthOptions() {
  return useQuery({
    queryKey: ["authOptions"],
    queryFn: async () => (await LoginService.readAuthOptions()).data,
  })
}
