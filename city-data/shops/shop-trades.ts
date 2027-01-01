import type { Trade } from '../../city-format/city.ts'
import type { Tags } from '../sources/openstreetmap.ts'

const OVERTURE: Record<string, Trade> = {
  fashion_and_apparel_store: 'fashion', second_hand_store: 'fashion',
  restaurant: 'restaurant', casual_eatery: 'restaurant', fast_food_restaurant: 'restaurant', food_court: 'restaurant',
  bar: 'bar', lounge: 'bar', dance_club: 'club', music_venue: 'other', brewery: 'bar', alcoholic_beverage_venue: 'bar',
  cafe: 'cafe', coffee_shop: 'cafe', smoothie_juice_bar: 'cafe',
  food_and_beverage_store: 'food', convenience_store: 'food', market: 'food', discount_store: 'food', winery: 'food',
  personal_or_beauty_service: 'beauty', personal_care_and_beauty_store: 'beauty',
  pharmacy_and_drug_store: 'pharmacy', vision_or_eye_care_clinic: 'optician',
  bank_or_credit_union: 'bank', flowers_and_gifts_store: 'flowers',
  hardware_home_and_garden_store: 'home', arts_crafts_and_hobby_store: 'home', animal_and_pet_store: 'home',
  books_music_and_video_store: 'books', toys_and_games_store: 'books', office_supply_store: 'books', printing_service: 'books',
  electronics_store: 'electronics', telecommunications_service: 'electronics',
  sporting_goods_store: 'sport', laundry_service: 'laundry', travel_service: 'office', real_estate_service: 'office',
  hotel: 'hotel', lodging: 'hotel', bed_and_breakfast: 'hotel', resort: 'hotel', shopping: 'other', specialty_store: 'other',
}

const SHOPS: Record<string, Trade> = {
  clothes: 'fashion', shoes: 'fashion', fashion: 'fashion', boutique: 'fashion', bag: 'fashion', jewelry: 'fashion', fabric: 'fashion',
  supermarket: 'food', convenience: 'food', bakery: 'food', pastry: 'food', butcher: 'food', seafood: 'food', greengrocer: 'food',
  deli: 'food', wine: 'food', alcohol: 'food', confectionery: 'food', health_food: 'food',
  hairdresser: 'beauty', beauty: 'beauty', cosmetics: 'beauty', perfumery: 'beauty', optician: 'optician', florist: 'flowers',
  gift: 'flowers', books: 'books', stationery: 'books', toys: 'books', kiosk: 'books', newsagent: 'books', copyshop: 'books',
  electronics: 'electronics', mobile_phone: 'electronics', computer: 'electronics', sports: 'sport', bicycle: 'sport',
  laundry: 'laundry', dry_cleaning: 'laundry', travel_agency: 'office', furniture: 'home', hardware: 'home', houseware: 'home',
  interior_decoration: 'home', doityourself: 'home', pet: 'home',
}

const AMENITIES: Record<string, Trade> = {
  bar: 'bar', pub: 'bar', nightclub: 'club', cafe: 'cafe', ice_cream: 'cafe', restaurant: 'restaurant', fast_food: 'restaurant',
  pharmacy: 'pharmacy', bank: 'bank',
}

export function tradeOfBusiness(category: string): Trade | undefined {
  return OVERTURE[category]
}

export function tradeOfTags(tags: Tags): Trade | undefined {
  if (tags.shop) return SHOPS[tags.shop] ?? 'other'
  if (/^(hotel|hostel|guest_house)$/.test(tags.tourism ?? '')) return 'hotel'
  return AMENITIES[tags.amenity]
}
