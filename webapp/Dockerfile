FROM node:22-alpine AS build

WORKDIR /app

ARG VITE_API_BASE_URL
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL

COPY package.json ./
RUN npm install

COPY . .
RUN npm run build

FROM node:22-alpine

WORKDIR /app
RUN npm install -g vite

COPY --from=build /app/dist ./dist

CMD ["sh", "-c", "vite preview --host 0.0.0.0 --port ${PORT:-4173}"]
