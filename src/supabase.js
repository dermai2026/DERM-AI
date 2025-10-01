import { createClient } from '@supabase/supabase-js'

const supabaseUrl = "https://lzahqtbfnxeqjpmkpplt.supabase.co"
const supabaseKey = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imx6YWhxdGJmbnhlcWpwbWtwcGx0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTkyODgxODMsImV4cCI6MjA3NDg2NDE4M30.gV0EUypSAmr0xQ5-V_b3xLvj2vt-rMsvl5KgRtIv--k"
export const supabase = createClient(supabaseUrl, supabaseKey)
