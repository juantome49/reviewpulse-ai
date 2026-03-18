'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { formatDistanceToNow } from 'date-fns'
import { es } from 'date-fns/locale'
import {
  StarIcon,
  SparklesIcon,
  CheckIcon,
  ArrowPathIcon
} from '@heroicons/react/24/solid'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'

export function ReviewCard({ review }: { review: any }) {
  const [isExpanded, setIsExpanded] = useState(false)
  const [customReply, setCustomReply] = useState('')
  const queryClient = useQueryClient()

  const generateMutation = useMutation({
    mutationFn: () => api.post(`/reviews/${review.id}/generate-reply`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['reviews'] })
      toast.success('Sugerencia generada')
    }
  })

  const replyMutation = useMutation({
    mutationFn: (data: any) => api.post(`/reviews/${review.id}/reply`, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['reviews'] })
      toast.success('Respuesta enviada')
      setIsExpanded(false)
    }
  })

  const getPlatformColor = (platform: string) => {
    const colors: Record<string, string> = {
      google: 'bg-red-100 text-red-800',
      yelp: 'bg-red-50 text-red-700',
      facebook: 'bg-blue-100 text-blue-800',
      tripadvisor: 'bg-green-100 text-green-800'
    }
    return colors[platform] || 'bg-gray-100 text-gray-800'
  }

  return (
    <motion.div layout className="p-6 hover:bg-gray-50 transition-colors">
      <div className="flex items-start justify-between">
        <div className="flex items-start gap-4">
          <div className="h-10 w-10 rounded-full bg-gradient-to-br from-indigo-400 to-purple-500 flex items-center justify-center text-white font-semibold">
            {review.author_name?.[0] || '?'}
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h4 className="text-sm font-semibold text-gray-900">{review.author_name}</h4>
              <span className={`px-2 py-0.5 rounded text-xs font-medium ${getPlatformColor(review.platform)}`}>
                {review.platform}
              </span>
            </div>
            <div className="mt-1 flex items-center gap-2">
              <div className="flex">
                {[...Array(5)].map((_, i) => (
                  <StarIcon key={i} className={`h-4 w-4 ${i < review.rating ? 'text-yellow-400' : 'text-gray-300'}`} />
                ))}
              </div>
              <span className="text-xs text-gray-500">
                {formatDistanceToNow(new Date(review.review_date), { addSuffix: true, locale: es })}
              </span>
            </div>
          </div>
        </div>
        <button onClick={() => setIsExpanded(!isExpanded)} className="text-gray-400 hover:text-gray-600">
          Responder
        </button>
      </div>

      <p className="mt-3 text-sm text-gray-700">{review.content}</p>

      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="mt-4 space-y-4"
          >
            {review.ai_suggestions?.[0] ? (
              <div className="bg-indigo-50 border border-indigo-200 rounded-lg p-4">
                <div className="flex items-center gap-2 mb-2">
                  <SparklesIcon className="h-4 w-4 text-indigo-600" />
                  <span className="text-sm font-medium text-indigo-900">
                    Sugerencia IA ({Math.round(review.ai_suggestions[0].confidence_score * 100)}%)
                  </span>
                </div>
                <p className="text-sm text-indigo-800 mb-3">{review.ai_suggestions[0].suggested_reply}</p>
                <div className="flex gap-2">
                  <button
                    onClick={() => replyMutation.mutate({
                      content: review.ai_suggestions[0].suggested_reply,
                      use_ai: true,
                      suggestion_id: review.ai_suggestions[0].id
                    })}
                    className="px-3 py-1.5 rounded-md text-xs font-medium bg-indigo-600 text-white hover:bg-indigo-700"
                  >
                    <CheckIcon className="h-3 w-3 inline mr-1" />
                    Usar
                  </button>
                  <button
                    onClick={() => generateMutation.mutate()}
                    disabled={generateMutation.isPending}
                    className="px-3 py-1.5 rounded-md text-xs font-medium bg-white text-gray-700 border border-gray-300"
                  >
                    <ArrowPathIcon className="h-3 w-3 inline mr-1" />
                    Regenerar
                  </button>
                </div>
              </div>
            ) : (
              <button
                onClick={() => generateMutation.mutate()}
                disabled={generateMutation.isPending}
                className="w-full py-2 border-2 border-dashed border-gray-300 rounded-lg text-sm text-gray-600 hover:border-indigo-300"
              >
                <SparklesIcon className="h-4 w-4 inline mr-2" />
                {generateMutation.isPending ? 'Generando...' : 'Generar respuesta con IA'}
              </button>
            )}

            <div>
              <textarea
                value={customReply}
                onChange={(e) => setCustomReply(e.target.value)}
                rows={3}
                className="w-full rounded-lg border-gray-300 text-sm"
                placeholder="O escribe tu propia respuesta..."
              />
              <div className="mt-2 flex justify-end gap-2">
                <button onClick={() => setIsExpanded(false)} className="px-4 py-2 text-sm text-gray-700">
                  Cancelar
                </button>
                <button
                  onClick={() => replyMutation.mutate({ content: customReply, use_ai: false })}
                  disabled={!customReply.trim()}
                  className="px-4 py-2 text-sm text-white bg-indigo-600 rounded-lg disabled:opacity-50"
                >
                  Enviar
                </button>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}
