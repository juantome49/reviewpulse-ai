export interface Review {
  id: string;
  business_id: string;
  platform: 'google' | 'yelp' | 'facebook' | 'tripadvisor' | 'direct';
  external_id: string;
  author_name: string;
  author_avatar_url?: string;
  rating: number;
  title?: string;
  content: string;
  sentiment?: string;
  sentiment_score?: number;
  topics?: string[];
  entities?: any[];
  keywords?: string[];
  urgency_level: number;
  status: 'pending' | 'replied' | 'flagged' | 'ignored';
  reply_content?: string;
  reply_generated_by_ai: boolean;
  reply_sent_at?: string;
  review_date: string;
  created_at: string;
  ai_suggestions?: AiSuggestion[];
}

export interface AiSuggestion {
  id: string;
  suggested_reply: string;
  confidence_score: number;
  tone_analysis?: any;
  alternative_replies?: string[];
  used: boolean;
  created_at: string;
}

export interface Business {
  id: string;
  name: string;
  category?: string;
  ai_personality: string;
  auto_reply_enabled: boolean;
  auto_reply_threshold: number;
}
