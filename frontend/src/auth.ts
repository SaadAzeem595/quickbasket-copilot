import {createContext,useContext} from 'react'
import type {api} from './api'

export const demo = document.documentElement.dataset.demo === 'true'
export const Auth=createContext<ReturnType<typeof api>|null>(null)
export function useApi(){return useContext(Auth)!}
