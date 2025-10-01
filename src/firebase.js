import { initializeApp } from "firebase/app";
import { getAuth, GoogleAuthProvider } from "firebase/auth";
import { getFirestore } from "firebase/firestore";

const firebaseConfig = {
  apiKey: "AIzaSyC1JZs9yEwz4u3jQwG_Fvju79wup5nBi8M",
  authDomain: "derm-ai-530ff.firebaseapp.com",
  databaseURL: "https://derm-ai-530ff-default-rtdb.asia-southeast1.firebasedatabase.app",
  projectId: "derm-ai-530ff",
  storageBucket: "derm-ai-530ff.firebasestorage.app",
  messagingSenderId: "981774641268",
  appId: "1:981774641268:web:62653731a014a340974921"
};

// Init
const app = initializeApp(firebaseConfig);

// Export Auth and Firestore
export const auth = getAuth(app);
export const db = getFirestore(app);
export const googleProvider = new GoogleAuthProvider();


