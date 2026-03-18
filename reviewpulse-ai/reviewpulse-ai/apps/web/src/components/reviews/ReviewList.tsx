'use client'

import { useQuery } from '@tanstack/react-query'
import { ReviewCard } from './ReviewCard'
import { api } from '@/lib/api'

export function ReviewList() {
  const { data: reviews, isLoading } = useQuery({
    queryKey: ['reviews'],
    queryFn: () => api.get('/business/123/reviews?status=pending').then(r => r.data.items)
  })

  if (isLoading) {
    return <div className="p-8 text-center text-gray-500">Cargando reseñas...</div>
  }

  if (!reviews?.length) {
    return (
      <div className="p-8 text-center">
        <p className="text-gray-500">No hay reseñas pendientes</p>
      </div>
    )
  }

  return (
    <div className="divide-y divide-gray-200">
      {reviews.map((review: any) => (
        <ReviewCard key={review.id} review={review} />
      ))}
    </div>
  )
}
